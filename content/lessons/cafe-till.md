---
slug: cafe-till
title: "Project: the café till"
topic: error-handling
kind: build
summary: "Track 1 in one program: a till with a menu, drink sizes, stock levels, orders typed at the keyboard, friendly errors instead of crashes, and a receipt."
goal: "Combine structs, enums, match, vectors, hash maps, Result and let else into a working till that never panics on bad input."
requires: [result-and-question-mark, hash-maps, methods, match]
api: ["split_once", "parse::<u32>()", "entry().or_insert()"]
tags: [project, till, errors, collections]
related: [price-calculator, cafe-cli, packages-and-crates]
---
## What you'll build

> **Key idea:** everything from Track 1 in **one program** the café could really use.

The price calculator from lesson 2.6 handled one drink and crashed on a typo. The till takes a whole
order, line by line. Each line is a drink, a size and a number of cups. It checks the stock, explains
every mistake, and prints a receipt when the order is done:

```text
Corner Café till. Menu:
  espresso   2.50
  latte      3.50
  mocha      3.80
  tea        2.20
Add a line (e.g. latte large 2), or done:
latte large 2
Added 2 x latte
Add a line (e.g. latte large 2), or done:
mocha medium 3
Sorry: only 2 mocha left today
Add a line (e.g. latte large 2), or done:
mocha small 2
Added 2 x mocha
Add a line (e.g. latte large 2), or done:
done
------ Corner Café ------
 2 x latte       8.60 Large
 2 x mocha       7.60 Small
Total           16.20
```

The lines after each question are what the user typed. The program uses: structs and an enum for
the data (chapter 4), `match` and `let ... else` (4.4, 4.5), a vector for the order and a hash map
for stock (chapter 5), and `Result` with `?` for every way a line can be wrong (6.2). It has about 160
lines, built in nine steps. Each step adds whole items to `src/main.rs`, in order.

## Steps

**Step 1. A new project and the data types**

```bash
cargo new cafe-till
cd cafe-till
```

Replace `src/main.rs` with the types. A drink size is an enum; a menu item and an order line are
structs. Prices are whole cents (lesson 2.2).

```rust
// src/main.rs (part 1 of 9)
use std::collections::HashMap;
use std::io;

#[derive(Debug)]
enum Size {
    Small,
    Medium,
    Large,
}

struct MenuItem {
    name: String,
    price_cents: u32,
}

struct OrderLine {
    name: String,
    size: Size,
    cups: u32,
    cents: u32,
}
```

`#[derive(Debug)]` lets the receipt print a size with `{:?}` (lesson 4.1).

**Step 2. Sizes from words**

The customer types "large"; the program needs `Size::Large`. A `from_word` associated function
returns an `Option`, because most words aren't sizes. `extra_cents` is a method, so every size knows
its own surcharge.

```rust
// src/main.rs (part 2 of 9)
impl Size {
    fn from_word(word: &str) -> Option<Size> {
        match word {
            "small" => Some(Size::Small),
            "medium" => Some(Size::Medium),
            "large" => Some(Size::Large),
            _ => None,
        }
    }

    fn extra_cents(&self) -> u32 {
        match self {
            Size::Small => 0,
            Size::Medium => 40,
            Size::Large => 80,
        }
    }
}
```

**Step 3. The menu**

```rust
// src/main.rs (part 3 of 9)
fn new_menu() -> Vec<MenuItem> {
    let mut menu = Vec::new();
    for (name, price_cents) in [
        ("espresso", 250),
        ("latte", 350),
        ("mocha", 380),
        ("tea", 220),
    ] {
        menu.push(MenuItem {
            name: String::from(name),
            price_cents,
        });
    }
    menu
}
```

The loop goes through an array of `(name, price)` tuples and destructures each one (lesson 2.3).
`price_cents` alone uses the field init shorthand (lesson 4.1). rustfmt (lesson 12.3) spreads these
lines out; that's why the step is longer than the idea.

**Step 4. Stock and prices**

```rust
// src/main.rs (part 4 of 9)
fn new_stock(menu: &[MenuItem]) -> HashMap<String, u32> {
    let mut stock = HashMap::new();
    for item in menu {
        stock.insert(item.name.clone(), 10);
    }
    stock.insert(String::from("mocha"), 2);
    stock
}

fn find_price(menu: &[MenuItem], name: &str) -> Option<u32> {
    for item in menu {
        if item.name == name {
            return Some(item.price_cents);
        }
    }
    None
}
```

Every drink starts with 10 portions, except mocha: only 2 portions of chocolate are left today.
`item.name.clone()` copies the name, because the hash map must own its keys (lesson 5.3) while the
menu keeps its own. `find_price` returns `Some(price)` or `None`, like the one in lesson 4.4.

**Step 5. Reading a line**

```rust
// src/main.rs (part 5 of 9)
fn parse_line(text: &str) -> Result<(&str, Size, u32), String> {
    let Some((name, rest)) = text.split_once(' ') else {
        return Err(String::from("type a drink, a size and a number of cups"));
    };
    let Some((size_word, cups_word)) = rest.split_once(' ') else {
        return Err(String::from(
            "type a size and a number of cups after the drink",
        ));
    };
    let Some(size) = Size::from_word(size_word) else {
        return Err(format!("{size_word} is not a size: small, medium or large"));
    };
    let Ok(cups) = cups_word.parse::<u32>() else {
        return Err(format!("{cups_word} is not a number of cups"));
    };
    if cups == 0 {
        return Err(String::from("order at least one cup"));
    }
    Ok((name, size, cups))
}
```

This function only reads the text and reports the first problem it finds:

- **`text.split_once(' ')`** splits the text at the first space and returns `Some((before, after))`,
  or `None` if there is no space. Two calls split "latte large 2" into three words.
- **`let ... else`** (lesson 4.5) either unpacks the value or returns an `Err` with a message.
- **`cups_word.parse::<u32>()`**: the `::<u32>` says which type to parse into, because here nothing
  else tells Rust (in lesson 6.2 the variable's type did). Rust programmers call `::<>` the
  *turbofish*.
- **`Result<(&str, Size, u32), String>`**: on success, a tuple of the drink's name, its size and the
  number of cups. The `&str` is a slice of `text` (lesson 3.4), so no text is copied. Chapter 9 explains
  how the compiler knows that slice stays valid.

**Step 6. Adding a line to the order**

```rust
// src/main.rs (part 6 of 9)
fn add_line(
    text: &str,
    menu: &[MenuItem],
    stock: &mut HashMap<String, u32>,
) -> Result<OrderLine, String> {
    let (name, size, cups) = parse_line(text)?;
    let Some(price) = find_price(menu, name) else {
        return Err(format!("{name} is not on the menu"));
    };
    let left = stock.entry(String::from(name)).or_insert(0);
    if cups > *left {
        return Err(format!("only {left} {name} left today"));
    }
    *left -= cups;
    let cents = (price + size.extra_cents()) * cups;
    let name = String::from(name);
    Ok(OrderLine {
        name,
        size,
        cups,
        cents,
    })
}
```

- **`parse_line(text)?`** passes any error from step 5 straight up: both functions use `String` as
  their error type (lesson 6.2).
- **`stock.entry(...).or_insert(0)`** gives a mutable reference to the drink's stock (lesson 5.3).
  `*left` reads it and `*left -= cups` lowers it.
- Only after every check passes does the function change the stock and build the `OrderLine`. A
  rejected line changes nothing.

**Step 7. The receipt**

```rust
// src/main.rs (part 7 of 9)
fn euros(cents: u32) -> String {
    format!("{}.{:02}", cents / 100, cents % 100)
}

fn print_receipt(order: &[OrderLine]) {
    println!("------ Corner Café ------");
    let mut total = 0;
    for line in order {
        let price = euros(line.cents);
        println!(
            "{:>2} x {:<9} {:>6} {:?}",
            line.cups, line.name, price, line.size
        );
        total += line.cents;
    }
    println!("Total {:>15}", euros(total));
}
```

`{:>2}`, `{:<9}` and `{:>6}` line the columns up (lesson 2.6); `{:?}` prints the size. The receipt
borrows the order as a slice, `&[OrderLine]`, because it only reads it.

**Step 8. The menu on screen and the keyboard**

```rust
// src/main.rs (part 8 of 9)
fn print_menu(menu: &[MenuItem]) {
    println!("Corner Café till. Menu:");
    for item in menu {
        println!("  {:<9} {:>5}", item.name, euros(item.price_cents));
    }
}

fn read_text() -> Option<String> {
    let mut text = String::new();
    let bytes = io::stdin()
        .read_line(&mut text)
        .expect("Failed to read line");
    if bytes == 0 {
        return None;
    }
    Some(String::from(text.trim()))
}
```

`read_line` returns how many bytes it read. **0 bytes** means the input has ended, which happens when
input comes from a file instead of a person. Then `read_text` returns `None` and the till finishes
instead of asking forever. Otherwise it returns the trimmed text as a new `String`.

**Step 9. Putting it together**

```rust
// src/main.rs (part 9 of 9)
fn main() {
    let menu = new_menu();
    let mut stock = new_stock(&menu);
    print_menu(&menu);

    let mut order = Vec::new();
    loop {
        println!("Add a line (e.g. latte large 2), or done:");
        let Some(text) = read_text() else { break };
        if text == "done" {
            break;
        }
        match add_line(&text, &menu, &mut stock) {
            Ok(line) => {
                println!("Added {} x {}", line.cups, line.name);
                order.push(line);
            }
            Err(message) => println!("Sorry: {message}"),
        }
    }
    print_receipt(&order);
}
```

`let Some(text) = read_text() else { break };` leaves the loop at the end of input. Each line goes
through `add_line`; its `Result` is handled by a `match`: an order line is added, an error is shown
with "Sorry:", and the loop asks again.

Run it with `cargo run` and type the order from the top of this lesson.

## Check your work

Try every kind of mistake. The till should answer each one, and never panic:

| You type | The till answers |
|---|---|
| `tea huge 1` | `huge is not a size: small, medium or large` |
| `tea small two` | `two is not a number of cups` |
| `latte` | `type a drink, a size and a number of cups` |
| `mocha medium 3` | `only 2 mocha left today` |
| `latte large 0` | `order at least one cup` |

All of these come from `Err` values, not panics; `expect` is left only on `read_line`, where a broken
keyboard really is something the till can't fix. Two things to notice:

- **`hot chocolate small 1`** is answered with `chocolate is not a size`. The till splits at spaces,
  so menu names must be one word. A better parser is a nice exercise once you know iterators
  (chapter 10).
- **Stock is shared across lines.** After `mocha small 2`, typing `mocha small 1` is refused: the
  hash map remembers what was already ordered.

If your output differs, compare your file with the nine parts in order: the program is exactly those
parts with a blank line between each.

## Recap

- Structs and enums model the data; `impl` blocks give `Size` its own behaviour.
- `Option` answers "is it there?" (`from_word`, `find_price`); `Result` answers "what went wrong?"
  (`parse_line`, `add_line`).
- `let ... else` and `?` keep the happy path flat and return errors early.
- A vector holds the order, a hash map the stock; `entry` updates a count in place.
- Bad input produces messages, not panics, and the program ends cleanly at the end of input.

**You've finished Track 1: you can now write a complete Rust program.** Next, Track 2 turns the till
into a library and a command-line tool, starting with packages and crates in lesson 7.1.
