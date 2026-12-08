# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.7
#   kernelspec:
#     display_name: py-sips (3.14.0)
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Abstracting a Pattern: Higher-Order Functions

# %% [markdown]
# ## Intro
#
# We start with three simple functions that all compute summations. We then notice what they have in common and abstract that pattern into a single, more general function.
#
# Along the way you will learn:
#
# - **Higher-order functions**: functions that operate on other functions, either by taking them as arguments or by returning them.
# - Two Python language features: 1) **lambda expressions** and 2) **decorators**.

# %% [markdown]
# ## Three summations
#
# 1. Sum of the natural numbers up to $n$: $\sum_{k=1}^{n} k$
#
# 2. Sum of the squares of the natural numbers up to $n$: $\sum_{k=1}^{n} k^2$
#
# 3. Sum of the cubes of the natural numbers up to $n$: $\sum_{k=1}^{n} k^3$
#
# Each one is easy to write on its own. Each test below is checked with `assert` (so a cell fails loudly if the answer is wrong and stays silent if it is right).

# %%
def sum_naturals(n):
    """Return 1 + 2 + ... + n."""
    total, k = 0, 1
    while k <= n:
        total, k = total + k, k + 1
    return total

# test: 1 + 2 + 3 = 6, and the closed form is n(n+1)/2
assert sum_naturals(3) == 6
assert sum_naturals(100) == 100 * 101 // 2  # 5050


# %%
def sum_squares(n):
    """Return 1^2 + 2^2 + ... + n^2."""
    total, k = 0, 1
    while k <= n:
        total, k = total + k * k, k + 1
    return total

# test: 1 + 4 + 9 = 14
assert sum_squares(3) == 14


# %%
def sum_cubes(n):
    """Return 1^3 + 2^3 + ... + n^3."""
    total, k = 0, 1
    while k <= n:
        total, k = total + k * k * k, k + 1
    return total

# test: 1 + 8 + 27 = 36
assert sum_cubes(3) == 36


# %% [markdown]
# ## The common pattern
#
# The three functions are nearly identical. The loop, the accumulator `total`, and the counter `k` are the same every time. The only difference is the term being added: `k`, then `k * k`, then `k * k * k`.
#
# In other words, each function sums a mathematical function $f$ evaluated at $k = 1, 2, \dots, n$ (the identity, the square, or the cube):
#
# $$\sum_{k=1}^{n} f(k)$$
#
# where $f(\cdot)$ can be filled in later, for example $f(x)=x$ or $f(x)=x^2$.
#
# We can capture this in code by making `f` a **parameter**. The function below takes another function as an argument, which makes it a higher-order function.

# %%
def sum_f(n, f):
    """Return f(1) + f(2) + ... + f(n)."""
    total, k = 0, 1
    while k <= n:
        total, k = total + f(k), k + 1
    return total


# %% [markdown]
# Notice that `sum_f()` takes a function as one of its arguments, and it calls that function with `f(k)` inside the loop. It does not need to know *what* `f` does, only that it can be called with a number.
#
# Let's define the identity function, which returns its input unchanged.

# %%
def identity(x):
    return x


# %% [markdown]
# Now we can test `sum_f()` by calling it directly.

# %%
assert sum_f(100, identity) == 5050


# %% [markdown]
# We can also wrap this call in a function, which gives us the same interface as the original `sum_naturals()`.

# %%
def sum_naturals_v2(n):
    return sum_f(n, identity)

assert sum_naturals_v2(100) == 5050


# %% [markdown]
# ### Lambda expressions
#
# For squares, we could define a `square()` function, but for something this small it is often more convenient to write the function inline with a **lambda expression**:
#
# ```
# lambda x: x * x
# ```
#
# You can think of it as an *anonymous function*: it has parameters (before the colon) and a single expression to return (after the colon), but no name and no `return` keyword. Here we pass one straight into `sum_f()`.

# %%
assert sum_f(3, lambda x: x * x) == 14


# %% [markdown]
# Lambdas are limited to a single expression, so for anything longer a regular `def` is better. (See [here](https://www.w3schools.com/python/python_lambda.asp) to learn more about lambda expressions.)
#
# The named alternative works just as well. Let's define `square()` and wrap it in a new version of the sum-of-squares function.

# %%
def square(x):
    return x * x

def sum_squares_v2(n):
    return sum_f(n, square)

assert sum_squares_v2(3) == 14


# %% [markdown]
# Summing cubes follows the same pattern. Try it yourself (see the exercises at the end).

# %% [markdown]
# ## A function that returns a function
#
# We can abstract the same pattern in a slightly different way. Instead of a function that takes `n` and `f` together and returns a number, we write a function that takes only `f` and **returns a new function** that is waiting for `n`.

# %%
def summation(f):
    """Return a function that computes f(1) + f(2) + ... + f(n) for any n."""
    def sum_to(n):
        total, k = 0, 1
        while k <= n:
            total, k = total + f(k), k + 1
        return total
    return sum_to


# %% [markdown]
# This time `summation()` both takes in a function and returns one, so it is higher-order in both senses.
#
# The inner function `sum_to()` uses `f`, which is not defined inside `sum_to()` itself but comes from the enclosing `summation()` call. The returned function *remembers* its `f`. This is called a **closure**, and it is what makes this pattern work.
#
# Let's try it on squares. `summation(square)` produces a new function, and we call that function with `3`.

# %%
sum_of_squares = summation(square)   # a function, not a number
assert sum_of_squares(3) == 14

# the two steps can also be chained into one expression
assert summation(square)(3) == 14


# %% [markdown]
# The payoff is that we can now *build* specialized functions in one line each, without repeating the loop.

# %%
sum_of_cubes = summation(lambda x: x ** 3)
assert sum_of_cubes(3) == 36


# %% [markdown]
# As before, we can wrap it in yet another version of the sum-of-squares function.

# %%
def sum_squares_v3(n):
    return summation(square)(n)

assert sum_squares_v3(3) == 14


# %% [markdown]
# ## Decorators
#
# Since `summation()` takes a function and returns a function, Python lets us apply it with a shortcut called a **decorator**. Writing `@summation` on the line above a `def` passes the new function through `summation()` and binds the result to the same name.

# %%
@summation
def sum_squares_v4(x):
    return x * x            # this is f(x), the term being summed


assert sum_squares_v4(3) == 14


# %% [markdown]
# Be careful about what is going on here. The body `x * x` defines the *term* $f(x)$, not the sum. After decoration, the name `sum_squares_v4` refers to the function returned by `summation()`, which takes `n` and computes the sum.
#
# The decorated code above is shorthand for the following.
#
# ```
# def sum_squares_v4(x):
#     return x * x
#
# sum_squares_v4 = summation(sum_squares_v4)
# ```
#
# Fully understanding decorators requires understanding function scope, closures, and so on. This seems to be a good tutorial: [Python Closures: Common Use Cases and Examples](https://realpython.com/python-closure/) by Real Python.

# %% [markdown]
# ## Summary
#
# | Version | Idea |
# |---|---|
# | `sum_naturals`, `sum_squares`, `sum_cubes` | Three copies of the same loop, differing only in the term |
# | `sum_f(n, f)` | Takes a **function as an argument** |
# | `summation(f)` | Takes a function and **returns a function** (a closure) |
# | `@summation` | Decorator syntax for `g = summation(g)` |
#
# The general lesson is that when you see code repeated with one small difference, you can often turn that difference into a parameter, even when the difference is itself a function.

# %% [markdown]
#
# ## Exercises
#
# 1. Write `sum_cubes_v2(n)` using `sum_f()` and a lambda expression.
# 2. Use `summation()` to build a function that sums $\frac{1}{k}$ for $k = 1, \dots, n$. Is the result what you expect for `n = 3`?
# 3. Use `summation()` to build a function for the sum of the first $n$ odd numbers, $\sum_{k=1}^{n}(2k-1)$. What do you notice about the results?
# 4. Python has a built-in `sum()`. Rewrite `sum_f()` in one line using `sum()` and a generator expression. (We used a `while` loop here for clarity, but a generator expression is more Pythonic. It's also more efficient and therefore preferred in practice.)

# %% [markdown]
# ## References
#
# [Higher-Order Functions](https://composingprograms.com/3ed/higher-order-functions/) in the book [Composing Programs](https://composingprograms.com/3ed/)

# %% [markdown]
#
