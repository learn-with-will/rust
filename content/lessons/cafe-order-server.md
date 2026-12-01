---
slug: cafe-order-server
title: "Project: the café order server"
topic: final-project
kind: build
summary: "The final project: a multithreaded order server with shared stock, an order route, unit-tested routing, and a graceful shutdown that joins every worker."
goal: "Combine the thread pool, Arc<Mutex<...>>, Drop, patterns and tests into an order server that serves the menu, takes orders and shuts down cleanly."
requires: [thread-pool, mutex-and-arc, drop-trait, unit-tests]
api: ["impl Drop for ThreadPool", "Arc<Mutex<HashMap>>", "incoming().take(n)"]
tags: [project, server, threads, shared-state, shutdown]
related: [thread-pool, single-threaded-server, async-with-tokio]
---
## What you'll build

> **Key idea:** the course's last project uses **almost every chapter**: ownership, structs, enums,
> patterns, collections, errors, traits, closures, tests, smart pointers and threads.

The café's order server. A browser or the counter's tablet can ask for the menu page, with live stock,
and place an order. Several requests are handled at once by the thread pool from lesson 20.2, the stock
is shared safely between workers, and when the server stops, every worker finishes its current job
first. A test run, with the server started as `cargo run -- 5` (stop after 5 requests):

```text
$ curl -i http://127.0.0.1:7878/
HTTP/1.1 200 OK
...
<h1>Corner Café</h1><ul><li>latte: 10 left</li><li>mocha: 1 left</li></ul>
$ curl -i "http://127.0.0.1:7878/order?item=mocha"
HTTP/1.1 200 OK
...
<p>One mocha coming up! 0 left.</p>
$ curl -i "http://127.0.0.1:7878/order?item=mocha"
HTTP/1.1 409 CONFLICT
...
<p>Sorry, no mocha left.</p>
```

(`$` marks what was typed; `...` stands for the headers from lesson 20.1. The quotes around the URL keep
the shell from treating `?` specially.)

The order route uses `GET` with the item in the URL, so you can try it from a browser's address bar. Real
web APIs use `POST` for orders, with the details in the request body; reading a body needs the headers,
which this server skips.

## Steps

**Step 1. The pool, ready to shut down**

Start from lesson 20.2's `cafe-server` package. Its `src/lib.rs` changes in three places. The sender
becomes an `Option`, so it can be taken out and dropped:

```rust
// src/lib.rs (part 1 of 7)
use std::collections::HashMap;
use std::sync::{Arc, Mutex, mpsc};
use std::thread;

type Job = Box<dyn FnOnce() + Send + 'static>;

pub struct ThreadPool {
    workers: Vec<Worker>,
    sender: Option<mpsc::Sender<Job>>,
}
```

`new` stores the sender wrapped in `Some`:

```rust
// src/lib.rs (part 2 of 7)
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
        ThreadPool {
            workers,
            sender: Some(sender),
        }
    }
```

`execute` borrows the sender with `as_ref()`; it's only `None` after shutdown has begun.

**Step 2. Shutting down with Drop**

```rust
// src/lib.rs (part 3 of 7)
    pub fn execute<F>(&self, job: F)
    where
        F: FnOnce() + Send + 'static,
    {
        self.sender.as_ref().unwrap().send(Box::new(job)).unwrap();
    }
}

impl Drop for ThreadPool {
    fn drop(&mut self) {
        drop(self.sender.take());
        for worker in self.workers.drain(..) {
            println!("Shutting down worker {}", worker.id);
            worker.thread.join().unwrap();
        }
    }
}

struct Worker {
    id: usize,
    thread: thread::JoinHandle<()>,
}
```

When the `ThreadPool` is dropped (lesson 14.2), `drop`:

1. takes the sender out and drops it, which **closes the channel** (lesson 15.2);
2. waits for each worker with `join`. `drain(..)` moves the workers out of the vector, because `join`
   needs ownership of the `JoinHandle`.

This uses the `workers`, `id` and `thread` fields that lesson 20.2's warnings complained about.

**Step 3. Workers that stop when the channel closes**

```rust
// src/lib.rs (part 4 of 7)
impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            loop {
                let message = receiver.lock().unwrap().recv();
                match message {
                    Ok(job) => job(),
                    Err(_) => break,
                }
            }
        });
        Worker { id, thread }
    }
}

pub type Stock = Mutex<HashMap<String, u32>>;
```

`recv()` returns `Err` once the channel is closed and empty, and the worker `break`s out of its loop:
the thread ends, and `join` in `drop` returns. As in lesson 20.2, the job is taken in a `let` statement,
so the lock is released before the job runs. `Stock` names the shared stock type, a `Mutex` around a
`HashMap` (lesson 18.2).

**Step 4. Routing, in the library**

```rust
// src/lib.rs (part 5 of 7)
/// Answers one request line with a status and an HTML body.
pub fn route(request_line: &str, stock: &Stock) -> (&'static str, String) {
    let path = request_line
        .strip_prefix("GET ")
        .and_then(|rest| rest.strip_suffix(" HTTP/1.1"))
        .unwrap_or("");
    if path == "/" {
        return ("200 OK", menu_page(stock));
    }
    let Some(item) = path.strip_prefix("/order?item=") else {
        return ("404 NOT FOUND", String::from("<p>Not on our menu.</p>"));
    };
    let mut stock = stock.lock().unwrap();
    match stock.get_mut(item) {
        Some(0) => ("409 CONFLICT", format!("<p>Sorry, no {item} left.</p>")),
        Some(left) => {
            *left -= 1;
            let body = format!("<p>One {item} coming up! {left} left.</p>");
            ("200 OK", body)
        }
        None => ("404 NOT FOUND", format!("<p>We don't sell {item}.</p>")),
    }
}
```

The routing is a plain function of the request line and the stock, with no network involved, so it can
be unit-tested (lesson 11.1):

- `strip_prefix` and `strip_suffix` cut `GET ` and ` HTTP/1.1` off the request line; anything that
  isn't a `GET` becomes `""` and falls through to the 404 page.
- The lock on the stock is held only inside this function: checking **and** lowering the count happen
  under one lock, so two tablets can never both sell the last mocha (the race condition from lesson
  15.4).
- `match stock.get_mut(item)` uses patterns (lesson 17.2): `Some(0)` sold out, `Some(left)` in stock,
  `None` not sold here.

**Step 5. The menu page**

```rust
// src/lib.rs (part 6 of 7)
fn menu_page(stock: &Stock) -> String {
    let stock = stock.lock().unwrap();
    let mut names: Vec<&String> = stock.keys().collect();
    names.sort();
    let lines: Vec<String> = names
        .iter()
        .map(|name| format!("<li>{name}: {} left</li>", stock[*name]))
        .collect();
    format!("<h1>Corner Café</h1><ul>{}</ul>", lines.concat())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn stock_of(item: &str, left: u32) -> Stock {
        Mutex::new(HashMap::from([(item.to_string(), left)]))
    }
```

A `HashMap`'s order isn't fixed (lesson 5.3), so the names are sorted before the page is built, with an
iterator chain (lesson 10.3).

**Step 6. Tests**

```rust
// src/lib.rs (part 7 of 7)
    #[test]
    fn an_order_lowers_the_stock() {
        let stock = stock_of("latte", 2);
        let (status, _) = route("GET /order?item=latte HTTP/1.1", &stock);
        assert_eq!(status, "200 OK");
        assert_eq!(stock.lock().unwrap()["latte"], 1);
    }

    #[test]
    fn sold_out_is_a_conflict() {
        let stock = stock_of("mocha", 0);
        let (status, body) = route("GET /order?item=mocha HTTP/1.1", &stock);
        assert_eq!(status, "409 CONFLICT");
        assert!(body.contains("no mocha left"));
    }
}
```

**Step 7. The server**

`src/main.rs` creates the shared stock and passes a clone of the `Arc` to every job:

```rust
// src/main.rs (part 1 of 3)
use std::collections::HashMap;
use std::env;
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::{Arc, Mutex};

use cafe_server::{Stock, ThreadPool, route};

fn main() {
    let limit: usize = env::args()
        .nth(1)
        .and_then(|text| text.parse().ok())
        .unwrap_or(usize::MAX);
    let stock: Arc<Stock> = Arc::new(Mutex::new(HashMap::from([
        (String::from("latte"), 10),
        (String::from("mocha"), 1),
    ])));
```

The `limit` is read from the first argument (lesson 13.1). Then the listener and the pool:

```rust
// src/main.rs (part 2 of 3)
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();
    println!("Listening on http://127.0.0.1:7878");
    let pool = ThreadPool::new(4);
    for stream in listener.incoming().take(limit) {
        let stream = stream.unwrap();
        let stock = Arc::clone(&stock);
        pool.execute(move || handle_connection(stream, &stock));
    }
    println!("Closing time");
}
```

`cargo run -- 5` stops after 5 connections: `take(limit)` ends the `for` loop, `main` prints "Closing
time", and the end of `main` drops `pool`, which runs the shutdown. Without an argument, `limit` is
`usize::MAX`: in practice, until you press Ctrl+C.

```rust
// src/main.rs (part 3 of 3)
fn handle_connection(mut stream: TcpStream, stock: &Stock) {
    let reader = BufReader::new(&stream);
    let Some(Ok(request_line)) = reader.lines().next() else {
        return;
    };
    let (status, body) = route(&request_line, stock);
    let response = format!(
        "HTTP/1.1 {status}\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {}\r\n\r\n{body}",
        body.len()
    );
    if let Err(error) = stream.write_all(response.as_bytes()) {
        eprintln!("could not answer: {error}");
    }
}
```

`handle_connection` no longer panics on a broken connection: an empty or unreadable request is simply
ignored, and a failed write is logged to standard error (lesson 13.1). One misbehaving client can't
take down a worker.

## Check your work

Run the tests first:

```bash
cargo test
```

Both unit tests pass (`an_order_lowers_the_stock` and `sold_out_is_a_conflict`). `cargo clippy
--all-targets` reports nothing.

Then start the server with `cargo run -- 5` and, in a second terminal, send the three requests from the
top of this lesson, then two more: `/order?item=tea` answers `404 NOT FOUND` with "We don't sell tea.",
and a request that isn't a `GET` (`curl -i -X POST http://127.0.0.1:7878/`) gets the 404 page. After the
fifth request the server's terminal shows:

```text
Listening on http://127.0.0.1:7878
Closing time
Shutting down worker 0
Shutting down worker 1
Shutting down worker 2
Shutting down worker 3
```

and the program ends by itself. A sixth `curl` can't connect any more.

## Recap

- Dropping the sender closes the channel; workers see `Err` from `recv()` and stop; `Drop` joins them.
- Routing lives in the library as a plain function, so it's unit-tested without a network.
- `Arc<Mutex<HashMap<...>>>` shares the stock; check and change it under one lock.
- `incoming().take(n)` limits the server for demos; leaving `main` drops the pool and shuts down
  cleanly.
- The project combines ownership, patterns, collections, closures, smart pointers, threads and tests.

**You've finished the course: from your first `cargo new` to a multithreaded server you understand line
by line.** For real services, the next step is an async web framework on top of Tokio (chapter 16); the
ideas are the ones you now know.
