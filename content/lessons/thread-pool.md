---
slug: thread-pool
title: "A thread pool"
topic: final-project
kind: task
summary: "Serve several customers at once: a ThreadPool of worker threads that take jobs from a shared channel, built from Arc, Mutex, channels and boxed closures."
goal: "Build a fixed-size thread pool whose workers take boxed closures from an Arc<Mutex<Receiver>>, use it in the server, and explain why not one thread per request."
requires: [single-threaded-server, channels, mutex-and-arc]
api: ["Box<dyn FnOnce() + Send>", "Arc<Mutex<Receiver<Job>>>", "pool.execute"]
tags: [threads, thread-pool, server, channels, project]
related: [single-threaded-server, cafe-order-server, mutex-and-arc]
---
## Why you need it

> **Key idea:** a **thread pool** keeps a fixed number of threads ready and hands each new job to a free
> one.

The server from lesson 20.1 handles one request at a time. The obvious fix, `thread::spawn` for every
connection, has a catch: a rush of requests (or someone flooding the server on purpose) would start
thousands of threads and could exhaust the machine. A pool sets an upper limit: with 4 workers, at most 4
requests are handled at once, and the rest wait their turn in a queue.

> **Thread pool:** a group of threads created in advance that wait for jobs, run one, then wait for the
> next.

The design follows the Rust Book's chapter 21.2: a channel (lesson 15.2) carries the jobs, and all
workers share its receiving end through `Arc<Mutex<...>>` (lesson 15.3).

## Try it

**Step 1. The pool.** Create `src/lib.rs` in the `cafe-server` package, so the pool is a library the
server uses (lesson 7.1):

```rust
// src/lib.rs (part 1 of 3)
use std::sync::{Arc, Mutex, mpsc};
use std::thread;

type Job = Box<dyn FnOnce() + Send + 'static>;

pub struct ThreadPool {
    workers: Vec<Worker>,
    sender: mpsc::Sender<Job>,
}
```

A **job** is any closure that can be called once (`FnOnce`), sent to another thread (`Send`) and
doesn't borrow short-lived data (`'static`, lesson 9.2). Each closure has its own type, so jobs are
boxed as trait objects (lesson 17.1); the `type` alias (lesson 18.2) keeps that long type readable.

```rust
// src/lib.rs (part 2 of 3)
impl ThreadPool {
    /// Creates a pool with `size` worker threads.
    ///
    /// # Panics
    ///
    /// Panics if `size` is zero.
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);
        let (sender, receiver) = mpsc::channel();
        let receiver = Arc::new(Mutex::new(receiver));
        let mut workers = Vec::with_capacity(size);
        for id in 0..size {
            workers.push(Worker::new(id, Arc::clone(&receiver)));
        }
        ThreadPool { workers, sender }
    }

    pub fn execute<F>(&self, job: F)
    where
        F: FnOnce() + Send + 'static,
    {
        self.sender.send(Box::new(job)).unwrap();
    }
}
```

- `new` creates the channel, wraps the receiver in `Arc<Mutex<...>>` so several workers can share it,
  and starts `size` workers. A pool of 0 threads makes no sense, so it panics; the doc comment's
  `# Panics` section says so (lesson 11.2).
- `execute` takes a closure with the same bounds as `thread::spawn`, boxes it and sends it down the
  channel.

**Step 2. The workers.**

```rust
// src/lib.rs (part 3 of 3)
struct Worker {
    id: usize,
    thread: thread::JoinHandle<()>,
}

impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            loop {
                let job = receiver.lock().unwrap().recv().unwrap();
                println!("Worker {id} got a job");
                job();
            }
        });
        Worker { id, thread }
    }
}
```

Each worker is a thread that loops forever: lock the receiver, wait for a job with `recv()`, run it.
One detail matters: the lock guard from `lock()` is a temporary, dropped at the end of the `let`
statement (lesson 9.3). So the mutex is released **before** `job()` runs, and other workers can take the
next job while this one works. With `while let Some(job) = receiver.lock().unwrap().recv().ok()`, the
guard would live for the whole loop body, and only one job could run at a time. The Rust Book points out
this exact trap, and a test confirms it: with `while let`, the fast request from step 4 waited 2.64 s
again.

**Step 3. Use it in the server.** In `src/main.rs`, add `use cafe_server::ThreadPool;` and change the
loop in `main`:

```rust
// src/main.rs (excerpt)
    let pool = ThreadPool::new(4);
    for stream in listener.incoming() {
        let stream = stream.unwrap();
        pool.execute(|| handle_connection(stream));
    }
```

The package is called `cafe-server`, so its library is `cafe_server` (lesson 7.1). The closure moves
`stream` in, because `handle_connection` takes it by value.

**Step 4. Build and test.**

```bash
cargo run
```

The build prints two warnings:

```text
warning: field `workers` is never read
 --> src\lib.rs:7:5
...
warning: fields `id` and `thread` are never read
  --> src\lib.rs:37:5
```

They're correct: nothing reads those fields yet. Lesson 20.3 uses them to shut the pool down cleanly.

Now repeat lesson 20.1's experiment: open `/slow` and then `/`. This time the fast page appears
straight away. In a test run, measured with `curl -w "%{time_total}"`, the fast request took 0.003 s
while a worker was still sleeping on the slow one (2.65 s with the single-threaded server). The server's
log shows different workers taking the two jobs:

```text
Listening on http://127.0.0.1:7878
Worker 0 got a job
Worker 2 got a job
Request: GET /slow HTTP/1.1
Request: GET / HTTP/1.1
```

Which worker takes which job, and the order of these lines, changes from run to run.

## Pool or a thread per request?

| | Thread per request | Thread pool |
|---|---|---|
| threads | one per connection, no limit | fixed, such as 4 |
| a flood of requests | may exhaust the machine | queues in the channel |
| start-up cost | per request | once |

This is also roughly what async runtimes like Tokio (chapter 16) do internally: a fixed set of threads
running many tasks. Real servers usually use such a runtime and a web framework; building the pool
yourself shows what's underneath.

## Common mistakes

- **Holding the lock while running the job.** Take the job in a `let` statement so the guard is dropped
  before `job()` runs.
- **Sharing the receiver without `Arc<Mutex<...>>`.** An `mpsc::Receiver` can't be cloned (lesson 15.2).
- **Forgetting `Send + 'static` on jobs.** They run on other threads, possibly after the caller is gone.
- **A pool with 0 threads.** Nothing would ever run; `new` checks with `assert!`.

## Going further

- *The Rust Programming Language*, [From Single-Threaded to Multithreaded Server](https://doc.rust-lang.org/book/ch21-02-multithreaded.html)

## Recap

- A thread pool runs jobs on a fixed number of worker threads, queuing the rest.
- Jobs are `Box<dyn FnOnce() + Send + 'static>` sent through a channel.
- Workers share the receiver through `Arc<Mutex<Receiver<Job>>>`.
- Take the job in a `let` statement so the lock is released before the job runs.
- With 4 workers, a slow request no longer blocks the others.

**You now have a server that serves several customers at once.** Next, lesson 20.3 turns it into the
café's order server, with shared stock and a clean shutdown.
