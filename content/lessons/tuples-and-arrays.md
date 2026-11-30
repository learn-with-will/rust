---
slug: tuples-and-arrays
title: "Tuples and arrays"
topic: basics
kind: concept
summary: "Group values: a tuple holds a fixed set of values of different types, an array a fixed number of values of one type."
goal: "Create tuples and destructure them, create arrays and read them by index, and explain what happens with an index past the end."
requires: [scalar-types]
api: ["tuple", "[T; N]", ".len()"]
tags: [tuples, arrays, indexing, destructuring]
related: [vectors, control-flow, patterns]
---
## Why you need it

> **Key idea:** some values belong **together**, and Rust has two built-in ways to group them.

A menu item has a name **and** a price. The café's opening hours are seven numbers, one per day.
Keeping each of those in a separate variable (`latte_name`, `latte_price`, `monday_hours`,
`tuesday_hours`, ...) quickly becomes a mess, and nothing tells the reader which values belong
together.

Rust has two **compound** types built into the language for this: tuples and arrays. Both have a
fixed size that can't change after they are created. (A list that can grow, like the lines of an
order, is a *vector*, in lesson 5.1.)

## Tuples

> **Key idea:** a tuple groups a **fixed** number of values, which can be of **different** types.

```rust
// src/main.rs
fn main() {
    let latte = ("Latte", 350);
    let (name, price) = latte;
    println!("{name} costs {price} cents");
    println!("Name again: {}", latte.0);
    println!("Price again: {}", latte.1);
}
```

```text
Latte costs 350 cents
Name again: Latte
Price again: 350
```

> **Tuple:** values in round brackets, separated by commas, such as `("Latte", 350)`. Its type
> lists each value's type in order.

There are two ways to get the values back out:

- **Destructuring:** `let (name, price) = latte;` splits the tuple into two new variables, matched
  by position. This works because the left side has the same shape as the tuple.
- **By position:** `latte.0` is the first value, `latte.1` the second. Positions start at 0.

You can write the type when you want to. The type of a piece of text in quotes is written `&str`
(lesson 3.4 explains the `&`):

```rust
// src/main.rs
fn main() {
    let order_line: (&str, u32, char) = ("Flat white", 2, 'L');
    let (drink, cups, size) = order_line;
    println!("{cups} x {drink}, size {size}");
}
```

```text
2 x Flat white, size L
```

A tuple with no values, `()`, has its own name: the **unit** type. It means "no value", and you'll
see it again in lesson 2.4, as the result of a function that returns nothing.

## Arrays

> **Key idea:** an array holds a **fixed** number of values, all of the **same** type.

```rust
// src/main.rs
fn main() {
    let opening_hours = [7, 7, 7, 7, 7, 8, 9];
    let saturday = opening_hours[5];
    println!("Saturday opens at {saturday}");
    println!("Days listed: {}", opening_hours.len());

    let mut cups_sold = [0; 7];
    cups_sold[0] = 42;
    println!("Monday: {}, Tuesday: {}", cups_sold[0], cups_sold[1]);
}
```

```text
Saturday opens at 8
Days listed: 7
Monday: 42, Tuesday: 0
```

> **Array:** values of one type in square brackets. Its type is written `[type; length]`, so
> `opening_hours` here has the type `[i32; 7]`.

What the example shows:

- `opening_hours[5]` reads one value by its **index**. Indexes start at 0, so Monday is `[0]` and
  Saturday is `[5]`.
- `.len()` gives the number of values.
- `[0; 7]` is a short way to write seven zeros.
- With `let mut`, single values can be changed: `cups_sold[0] = 42;`. The length can't change.

The length is part of the type: a `[i32; 7]` and a `[i32; 8]` are different types. That is why an
array suits data whose size is known in advance, like days of the week, and a vector suits an
order, where customers keep adding items.

## Indexes past the end

> **Key idea:** Rust **checks** every index and never reads memory outside an array.

There is no ninth day of the week, so what happens with an index that's too big?

```rust
// src/main.rs
fn main() {
    let opening_hours = [7, 7, 7, 7, 7, 8, 9];
    let day = 10;
    println!("{}", opening_hours[day]);
}
```

```text
error: this operation will panic at runtime
 --> src\main.rs:4:20
  |
4 |     println!("{}", opening_hours[day]);
  |                    ^^^^^^^^^^^^^^^^^^ index out of bounds: the length is 7 but the index is 10
  |
  = note: `#[deny(unconditional_panic)]` on by default
```

Here the compiler could see the mistake, because `day` is always 10. Usually the index is only
known while the program runs, for example a day number typed by a user. Then Rust checks it at
that moment. If it is too big, the program stops (it **panics**) with a message like
`index out of bounds: the len is 7 but the index is 10`, instead of reading whatever memory comes
after the array.

> **You might think:** reading past the end of an array returns some leftover value, as in C.
> **Actually:** Rust **always** checks the index. A bad index stops the program with a clear
> message; it never returns random memory.

Stopping isn't friendly either, so lesson 5.1 shows `.get()`, which lets your code handle a
missing value instead.

## Choosing between them

| You have | Use |
|---|---|
| a few values of different types that belong together | a tuple |
| a fixed number of values of one type | an array |
| a list that grows or shrinks | a vector (lesson 5.1) |
| values with names, like `name` and `price` | a struct (lesson 4.1) |

Tuples are handy for two or three values, but `latte.1` doesn't say what the `1` means. Once the
café's menu items get more fields, lesson 4.1 replaces the tuple with a **struct**, where every
value has a name.

## Common mistakes

- **Counting from 1.** The first value is `[0]` in an array and `.0` in a tuple.
- **Trying to add to an array.** Its length is fixed; use a vector for a growing list.
- **Mixing types in an array.** `[350, "Latte"]` doesn't compile; all values must have one type.
- **Destructuring into the wrong shape.** `let (a, b) = ("Latte", 350, 'L');` fails: the left side
  needs three names.

## Going further

- *The Rust Programming Language*, [Data Types: compound types](https://doc.rust-lang.org/book/ch03-02-data-types.html#compound-types)
- *Standard library*, [arrays](https://doc.rust-lang.org/std/primitive.array.html) and
  [tuples](https://doc.rust-lang.org/std/primitive.tuple.html)

## Recap

- A tuple groups a fixed number of values of different types; read them with destructuring or
  `.0`, `.1`, ...
- `()` is the unit type: no value.
- An array holds a fixed number of values of one type, written `[type; length]`; indexes start at 0.
- Every index is checked: a constant bad index is a compile error, a bad index at run time stops
  the program.
- Use a vector for growing lists and a struct for named values.

**You now know how to group values in tuples and arrays.** Next, lesson 2.4 packs code into
functions.
