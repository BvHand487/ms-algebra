# ms-algebra

(WIP) A Python library for experimenting with multisign algebra: as described in the following paper: https://arxiv.org/pdf/2512.05421

## 1. Algebraic Properties

| Property | Addition (⊕) | Multiplication (⊗) |
|---|:---:|:---:|
| Identity        | ✓ | ✓   |
| Unique inverse  | ✗ | ✓*  |
| Commutativity   | ✓ | ✓   |
| Associativity   | ✗ | ✓   |
| Distributivity  | — | ✓   |

\* For non-zero numbers.

## 2. Features

- Algebras with two or more distinct rays (signs).
- Operations:
  1. Addition (⊕)
  2. Multiplication (⊗)
- Generic type enforcement for the underlying number types.
- Support for numbers of type `float` and `Fraction`.
- Configurable ray names and display prefixes.

**Notes:**
- Addition is associative for triples involving at most two distinct rays.
- Every nonzero element has exactly \(s - 1\) additive inverses.
- Distributivity refers to multiplication over addition.

## 3. Example

```python
import msalg

# pleccatives
P = msalg.Algebra(
    float,
    msalg.Ray("positive", ""),
    msalg.Ray("negative", "-"),
    msalg.Ray("pleccative", "|"),
)

a = P.num(1, 5) # +5.0
b = P.num(3, 8) # |8.0

print(a + b)  # |3.0
print(a * b)  # |40.0
```

Each number belongs to a specific algebra and consists of a ray and a magnitude. Zero is shared between all rays.

## 4. Testing

Tests are written using [pytest](https://pytest.org/).

Run the test suite with:

```bash
uv run pytest
```

## 5. Installation & Development

Clone the repository and install its dependencies using [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Run the example application:

```bash
uv run main.py
```

Build the distributable package:

```bash
uv build
```
