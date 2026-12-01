---
slug: single-threaded-server
title: "A single-threaded web server"
topic: final-project
kind: task
summary: "Start the order server with the standard library: listen with TcpListener, read a request line, send back a page, and see why one slow request blocks everyone."
goal: "Accept connections with TcpListener, read the request line with BufReader, build an HTTP response, and explain the single-thread bottleneck."
requires: [threads, strings, result-and-question-mark]
api: ["TcpListener::bind", "BufReader::lines", "write_all"]
tags: [networking, http, tcp, server, project]
related: [thread-pool, cafe-order-server, async-with-tokio]
---
## Why you need it

> **Key idea:** a web server is a program that **listens** on a network port, **reads** requests and
> **writes** responses.

The final project gives the café an order server: the menu page in a browser, orders from a tablet
at the counter. Real servers are usually built on frameworks, but the Rust Book builds one with the
standard library alone, and that's what this chapter does too: you'll see exactly what a web server
does, using ownership, threads, channels and `Drop` from the earlier chapters.

> **HTTP:** the text-based protocol browsers use. A request starts with a line such as
> `GET / HTTP/1.1`; a response starts with a status line such as `HTTP/1.1 200 OK`, followed by headers,
> an empty line and the body.

## Try it

**Step 1. A new package.** Call it `cafe-server`. It needs no dependencies.

```bash
cargo new cafe-server
cd cafe-server
```

**Step 2. Listen for connections.**

```rust
// src/main.rs (part 1 of 2)
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;
use std::time::Duration;

fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();
    println!("Listening on http://127.0.0.1:7878");
    for stream in listener.incoming() {
        let stream = stream.unwrap();
        handle_connection(stream);
    }
}
```

- `TcpListener::bind` opens port 7878 on `127.0.0.1`, the computer's own address, so only programs on
  your computer can connect. It returns a `Result` (the port may be in use); `unwrap` is fine for a first
  version.
- `listener.incoming()` is an iterator (lesson 10.2) that waits for each new connection and yields a
  `TcpStream`: a two-way channel to one client.

**Step 3. Answer each request.**

```rust
// src/main.rs (part 2 of 2)
fn handle_connection(mut stream: TcpStream) {
    let reader = BufReader::new(&stream);
    let request_line = reader.lines().next().unwrap().unwrap();
    println!("Request: {request_line}");

    let (status, body) = match request_line.as_str() {
        "GET / HTTP/1.1" => ("200 OK", "<h1>Corner Café</h1><p>latte 3.50, tea 2.20</p>"),
        "GET /slow HTTP/1.1" => {
            thread::sleep(Duration::from_secs(3));
            ("200 OK", "<p>Sorry for the wait!</p>")
        }
        _ => ("404 NOT FOUND", "<p>Not on our menu.</p>"),
    };
    let response = format!(
        "HTTP/1.1 {status}\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {}\r\n\r\n{body}",
        body.len()
    );
    stream.write_all(response.as_bytes()).unwrap();
}
```

- `BufReader` reads from the stream in chunks; `.lines().next()` gives the first line, the **request
  line**. (The first `unwrap` handles the `Option`, the second the read's `Result`.) The rest of the
  request, its headers, is ignored for now.
- A `match` on the request line picks the status and body (lesson 4.4); `/slow` pretends to be a slow
  page by sleeping for 3 seconds.
- The response: status line, two headers, an empty line (`\r\n\r\n`, HTTP's line ending), then the
  body. `Content-Length` must be the body's length in **bytes**, which is what `len()` returns (lesson
  5.2): the `é` in "Café" counts twice.

**Step 4. Run it and ask for pages.** Start it with `cargo run` and open http://127.0.0.1:7878 in a
browser, or use `curl` in a second terminal (it ships with Windows 10 and later, macOS and most Linux
systems):

```bash
curl -i http://127.0.0.1:7878/
```

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 48

<h1>Corner Café</h1><p>latte 3.50, tea 2.20</p>
```

`-i` shows the status line and headers too. Any other path gets the 404 page:

```text
HTTP/1.1 404 NOT FOUND
Content-Type: text/html; charset=utf-8
Content-Length: 23

<p>Not on our menu.</p>
```

The server's own terminal logs every request line (`Request: GET / HTTP/1.1`, ...). Stop it with
Ctrl+C.

## One slow request blocks everyone

> **Key idea:** with one thread, the server handles **one connection at a time**.

Open http://127.0.0.1:7878/slow in one browser tab and, straight away, http://127.0.0.1:7878/ in
another. The fast page doesn't appear until the slow one is done. In a test run, the fast request sent
0.3 s after the slow one took 2.65 s to answer, by curl's own timer: it waited in line behind the
sleeping request.

The `for` loop calls `handle_connection` and only takes the next connection when it returns. At the café
at lunchtime, one customer's slow payment would freeze the menu for everyone. Lesson 20.2 fixes this
with a pool of threads.

## Common mistakes

- **A wrong `Content-Length`.** Use the body's byte length, `body.len()`, not its number of characters.
- **`\n` instead of `\r\n`.** HTTP separates lines with `\r\n`; the blank line after the headers is
  `\r\n\r\n`.
- **"Address already in use".** An old copy of the server is still running; stop it, or use another port.
- **Binding to `0.0.0.0` while testing.** That accepts connections from other computers too; keep
  `127.0.0.1` until you mean it.

## Going further

- *The Rust Programming Language*, [Building a Single-Threaded Web Server](https://doc.rust-lang.org/book/ch21-01-single-threaded.html)
- *Standard library*, [`TcpListener`](https://doc.rust-lang.org/std/net/struct.TcpListener.html)
  and [`BufReader`](https://doc.rust-lang.org/std/io/struct.BufReader.html)
- MDN, [An overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)

## Recap

- `TcpListener::bind` listens on a port; `incoming()` yields one `TcpStream` per connection.
- An HTTP request starts with a line like `GET / HTTP/1.1`; read it with `BufReader::lines`.
- A response is a status line, headers, `\r\n\r\n`, then the body, written with `write_all`.
- `Content-Length` counts bytes.
- A single thread serves one connection at a time, so one slow request delays all others.

**You now have a working web server built from the standard library.** Next, lesson 20.2 serves several
customers at once with a thread pool.
