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
# # Computing a Square Root: A Few Lessons in Programming

# %% [markdown] id="L6aADePkQiNm"
# ## Intro
#
# How do we compute the square root of a number in Python? Probably the easiest way is to use the built-in `math.sqrt()` function. For example,

# %%
import math

print(math.sqrt(2))


# %% [markdown]
# That's easy enough, but how would you implement it yourself? This exercise might be small, but it teaches a few lessons that apply well beyond square roots:
#
# 1. **Testing:** a program that works on typical inputs can still fail badly on extreme ones.
# 2. **Modular code:** breaking a program into small pieces makes it easier to understand and test.
# 3. **Recursive thinking:** A different way to express repetition, where a function calls itself.
# 4. **Floating-point numbers:** computers store real numbers with limited precision, and this affects how we write algorithms.

# %% [markdown]
# ## Newton's Method
#
# There are many ways to compute a square root. One of the oldest and most efficient is Newton's method.
#
# To compute sqrt(x)
#
# * start with an initial guess y
# * Repeatedly improve the guess by replacing it with the mean of y and x/y.
#
# Why does this work intuitively? If y is too big, then x/y is too small (and vice versa), because their product is exactly x. So the true root lies between them, and their mean is a better guess than either.
#
# For example, let's try sqrt(2) and pick the initial guess y = 1.
#
# | estimation (y) | quotient (x/y)      | mean ((y + x/y) / 2) |
# |----------------|---------------------|----------------------|
# | 1              | 2 / 1 = 2           | 1.5                  |
# | 1.5            | 2 / 1.5 = 1.3333    | 1.4167               |
# | 1.4167         | 2 / 1.4167 = 1.4117 | 1.4142               |
# | ...            | ...                 | ...                  |
#
# The number of correct digits roughly doubles with each step, so the method converges very fast.
#
# We stop when the guess is "good enough". As a first attempt, let's say a guess is good enough when the difference between its square and x is less than a small tolerance, say 0.001.
#
# We'll implement this algorithm in two styles and compare them.

# %% [markdown] id="BECYJAFyQiNq"
# ## Approach 1: a loop
#
# It's a natural approach. Most of us will write it this way.

# %% id="zkwyaT9TQiNs"
def my_sqrt(x):
    guess = 1.0
    while abs(guess * guess - x) > 0.001:
        guess = (guess + x / guess) / 2
    return guess


# %% [markdown] id="QixDIc4MQiNu"
# Let's test it.

# %% colab={"base_uri": "https://localhost:8080/"} id="Jkf20A_pQiNu" outputId="9aa23f15-2b16-4050-d1aa-8fa522cafedd"
my_sqrt(2)

# %% colab={"base_uri": "https://localhost:8080/"} id="_Zqpk9WSQiNw" outputId="25f9c9ff-df8d-41a8-a383-2d11e6bc7905"
my_sqrt(1000000000000)

# %% [markdown] id="gk4xd596QiNx"
# So far so good, but don't forget to test extreme cases: very small and large numbers.

# %% colab={"base_uri": "https://localhost:8080/"} id="F2c-uu5zQiNy" outputId="be2acbf2-50b7-4778-9643-c92106297243"
# a very small number: the correct answer is 0.01
my_sqrt(0.0001)

# %% id="3ujZJFToQiNy"
# a very large number
# WARNING: this call never returns. You would have to interrupt the kernel manually.
# Remove the leading '#' only if you want to see for yourself.
# my_sqrt(1e60)

# %% [markdown] id="i4_mt4fiQiNz"
# The result for the small number is wrong (we got about 0.0323 instead of 0.01), and the call for the large number runs forever.
#
# The `math.sqrt()` in Python `math` package certainly won't have problem with small and large numbers:

# %% colab={"base_uri": "https://localhost:8080/"} id="z66sTYY9QiN0" outputId="625f31de-2126-4ae3-e313-56fba75ac2e8"
# the math.sqrt() in Python can handle small and large numbers
print(math.sqrt(0.0001))
print(math.sqrt(1e60))

# %% [markdown] id="t0hTpN7hQiN0"
# Can you figure out why our simple implementation fails? Give it a try before reading on.

# %%
# you can attempt you fix here



# %% [markdown]
# ### Why did it fail?
#
# The culprit is the fixed tolerance of 0.001 in our "good enough" test.
#
# * **Small numbers.** For `x = 0.0001` the true root is 0.01, but any guess whose *square* is within 0.001 of `x` is accepted. The guess 0.0323 squares to about 0.00104, which is within 0.001 of 0.0001, so the loop stops far too early. The tolerance is huge compared to `x` itself.
# * **Large numbers.** Floating-point numbers have limited precision, so near `x = 1e60` ($10^{60}$) neighboring numbers are very far apart. The cell below shows that even the best possible guesses cannot square to within 0.001 of `x`. The loop can never stop.

# %%
x = 1e60
print(f"gap between x={x} and the next float: {math.ulp(x)}")

best = math.sqrt(x)

# math.nextafter(x, y, steps=1) returns the next representable floating-point
# value after x moving in the direction of y.
candidates = (
    ("next float smaller than the best", math.nextafter(best, 0)),
    ("best / true root", best),
    ("next float larger than the best", math.nextafter(best, math.inf)),
)

col1_w = max(len(label) for label, _ in candidates)
print()
print(f"{'candidate':<{col1_w}} | {'guess':<24} | {'|guess^2 - x|':<14}")
print("-" * (col1_w + 44))
for label, g in candidates:
    print(f"{label:<{col1_w}} | {g:<24.17g} | {abs(g * g - x):<14.3g}")


# %% [markdown]
# The lesson: an absolute tolerance doesn't work across scales. We need a relative one. We'll fix this shortly.
#
# For now, let's look at the second style of writing the same algorithm.

# %% [markdown]
# ## Approach 2
#
# Now,  we take a more modular approach. We break the problem into smaller pieces, each of which is easier to reason about.

# %% id="OXDbicr0RI-A"
def is_good_enough(guess, x):
    return abs(guess * guess - x) < 0.001

def improve(guess, x):
    return (guess + x / guess) / 2

def sqrt_iter(guess, x):
    if (is_good_enough(guess, x)):
        return guess
    else:
        return sqrt_iter(improve(guess, x), x)

def my_sqrt_v2(x):
    return sqrt_iter(1, x)


# %% colab={"base_uri": "https://localhost:8080/"} id="BXZnLrJPSh9o" outputId="b5846028-3762-4db2-df5c-6b7c16a36541"
# test square root of 2 using the new implementation
print(my_sqrt_v2(2))


# %% [markdown] id="IAYflD8WTdzu"
# The algorithm is now divided into three small pieces:
#
# 1. `is_good_enough()` checks whether a guess is good enough;
# 2. `improve()` improves the current guess;
# 3. `sqrt_iter()` repeats the process until the guess is good enough.
#
# Note that `sqrt_iter()` calls itself. This is a *recursive function*, and it takes the place of the `while` loop in Approach 1.

# %% [markdown] id="TuGZ8NZlURq1"
# ### Hiding the helpers
#
# The three helper functions don't need to be visible outside `my_sqrt_v2()`, so we can define them *inside* it:

# %% id="lrrp9_6RRLHq"
def my_sqrt_v2_nested(x):

    def sqrt_iter(guess, x):
        if is_good_enough(guess, x):
            return guess
        else:
            return sqrt_iter(improve(guess, x), x)

    def is_good_enough(guess, x):
        return abs(guess * guess - x) < 0.001

    def improve(guess, x):
        return (guess + x / guess) / 2

    return sqrt_iter(1, x)


# %% [markdown]
# The order of the inner definitions doesn't matter: Python looks up `is_good_enough` and `improve` only when `sqrt_iter` is *called*, by which time all three exist.

# %% [markdown] id="WVVMutMvQiN1"
# ### Letting the helpers see `x`
#
# Further, the helpers no longer need `x` as a parameter, because inner functions can read the variables of the function that contains them. This is called a *closure*.

# %% colab={"base_uri": "https://localhost:8080/"} id="bs5mr5YQQiN1" outputId="c878daa0-eb92-46c3-d10b-bcc77069b05e"
def my_sqrt_v2_closure(x):

    def sqrt_iter(guess):
        if is_good_enough(guess):
            return guess
        else:
            return sqrt_iter(improve(guess))

    def is_good_enough(guess):
        return abs(guess * guess - x) < 0.001

    def improve(guess):
        return (guess + x / guess) / 2

    return sqrt_iter(1)


# %%
print(my_sqrt_v2_closure(2))

# %% [markdown]
# Now test it on small and large numbers yourself. It has the same underlying problem as Approach 1. One difference: for very large inputs you will get a `RecursionError` instead of an endless loop. Python limits how deeply functions can call themselves (about 1000 levels by default), so the program stops with an error rather than running forever.

# %%
# capture the RecursionError exception and print a message instead of crashing the kernel.
try:
    my_sqrt_v2_closure(1e60)
except RecursionError:
    print("RecursionError: too many nested calls, same root cause as before")


# %%
# more test cases by yourself below

# %% [markdown]
# ### What to take away from Approach 2
#
# 1. **Modular coding.** Each function does one thing, so the code is easier to write, read and maintain, especially in large projects. When the same logic is needed in many places, you write it once as a function and reuse it. You can test one piece at a time, which makes bugs easier to find, and you can upgrade one piece (say, a better `is_good_enough()`) without touching the rest.
#
# 2. **Recursive thinking.** A recursive function solves a problem by reducing it to a smaller or simpler version of the same problem. Here it replaces the loop. The benefit is not obvious in this example, but some problems become much easier when you think recursively. See, for example, the "counting change" example in section 1.2.2 of [SICP](https://web.mit.edu/6.001/6.037/sicp.pdf), page 51.
#
#    A caveat: the book uses Scheme, which turns this kind of recursion into a loop automatically. Python does not, so a deep recursion in Python can hit the recursion limit. In everyday Python, a loop is often the better choice for simple repetition.
#
# There is one more point. Approach 2 is written in a *functional style*: functions compute and return values rather than updating variables. We won't go into the details here. If you're curious, [this chapter](https://adv-r.hadley.nz/fp.html) from a book about R is an easy introduction (the ideas carry over to Python).

# %% [markdown]
# ## Fix the small/large number problem
#
# The problem is the fixed threshold in `is_good_enough()`. The fix is to make the threshold *relative* to the size of x: a guess is good enough if its square is within, say, one $10^{10}th$ of x.
#
# Let's fix it in our approach 1.

# %% id="9fS5F7RAQiN2"
def my_sqrt_fix(x, rel_tol=1e-10):
    guess = 1.0
    while abs(guess * guess - x) > rel_tol * x:
        guess = (guess + x / guess) / 2
    return guess


# %% colab={"base_uri": "https://localhost:8080/"} id="awyrZzHXQiN2" outputId="53fff410-b0b3-40ae-c74c-3de9aa71ca06"
# testing
print(my_sqrt_fix(2))
print(my_sqrt_fix(0.0001))
print(my_sqrt_fix(1e60))

# %% [markdown] id="KYRsF4LVQiN3"
# **Exercise:** can you fix the small/large number problem in Approach 2? Hint: Modify the `is_good_enough()` function. Only one function needs to be changed. That is the payoff of modular code.

# %% id="JFF-W8RiQiN3"
# your code here

# %% [markdown]
# ## Is it fixed now? Not quite
#
# Our fix handles ordinary small and large numbers, but it still has problems at the edges.
#
# **Exercise:** can you find inputs for which `my_sqrt_fix` gives a wrong answer, raises an error, or never returns? Think about the following candidates. (Careful: some may run forever, so be ready to interrupt the kernel.)
#
# * `0.0`
# * `float("inf")` and `float("nan")`
# * a negative number
# * a tiny number such as `1e-320`
# * the literals `1e380` and `1e-380`. First, evaluate them on their own to see what Python makes of them.

# %%
# Can you find a way to crash, hang or fool the implementation above?


# %% [markdown]
# ### What goes wrong
#
# * **Python's float range is finite**, roughly $10^{-308}$ to $1.8 \times 10^{308}$. Outside that range, Python silently rounds: the literal `1e380` becomes `inf` and `1e-380` becomes `0.0`. So those two inputs are really tests of `inf` and `0.0`, not of huge and tiny numbers.
# * **`0.0`** returns about `1.1e-162` instead of exactly 0. The relative tolerance `rel_tol * x` is zero, so the loop only stops when `guess * guess` underflows to 0.
# * **`inf` and `nan`** silently return `1.0`. Every comparison involving `nan` is false, and `inf - inf` is `nan`, so the loop condition is false on the very first check and the loop never runs. This is the worst kind of failure: a wrong answer with no error.
# * **Negative numbers** have no real square root, but our code doesn't notice. Depending on the input it either raises a `ZeroDivisionError` (try `-1.0`) or loops forever (try `-2.0`).
# * **Subnormal numbers** (below about $2.2 \times 10^{-308}$) have much less precision than normal floats. For `1e-320` we get `1.00002e-160` instead of `9.99994e-161`, which is wrong in the 5th digit. Our test squares the guess, and the square of a tiny number is where precision is lost.
#
# A robust implementation should:
#
# 1. **Handle special values explicitly**: reject `nan` and negative numbers with an error, and return `0.0` and `inf` unchanged.
# 2. **Start from a good initial guess.** Starting at 1.0 (or at $x$) takes hundreds of iterations when $x$ is near $10^{300}$, because each step roughly halves the guess. We can read the binary exponent of $x$ using `math.frexp()` and start with a guess of about the right size. Then only a handful of iterations are needed.
# 3. **Stop when the guess stops changing** instead of squaring it, which avoids the precision problem with tiny numbers.
# 4. **Always terminate**, by capping the number of iterations.

# %%
def my_sqrt_robust(x: float, rel_tol: float = 1e-14, max_iter: int = 100) -> float:
    # Special values
    if x != x or x < 0:  # x != x is only true for nan
        raise ValueError("x must be a non-negative real number")
    if x == 0.0 or x == math.inf:
        return x

    # x = mantissa * 2**exponent (where mantissa is in [0.5, 1.0)), so sqrt(x) is about 2**(exponent // 2).
    # This guess is within a factor of about 2 of the true answer.
    _, exponent = math.frexp(x)
    guess = math.ldexp(1.0, exponent // 2)

    for _ in range(max_iter):
        new_guess = 0.5 * (guess + x / guess)
        # Stop when the relative change is tiny (independent of scale)
        if abs(new_guess - guess) <= rel_tol * new_guess:
            return new_guess
        guess = new_guess

    return guess


# %% [markdown]
# Note: the above robust implementation uses `frexp()` and `ldexp()` from the math module to read the binary exponent of `x` and start with a guess of about the right size. We can remove the dependence on math module by implementing those two functions ourselves. However, we do not pursue that here.
#
# Let's compare it with `math.sqrt()` across the whole range of floats, including the extreme and subnormal values.

# %%
test_values = [5e-324, 1e-320, 1e-310, 1e-4, 0.5, 2, 1e12, 1e60, 1e300, 1.7976931348623157e308]

for v in test_values:
    ours, reference = my_sqrt_robust(v), math.sqrt(v)
    rel_err = abs(ours - reference) / reference
    print(f"x = {v:<10.3g}  sqrt = {ours:<12.6g}  relative error = {rel_err:.1e}")

print(my_sqrt_robust(0.0), my_sqrt_robust(math.inf))

for bad in (-1.0, math.nan):
    try:
        my_sqrt_robust(bad)
    except ValueError as e:
        print(f"{bad}: ValueError: {e}")


# %% [markdown]
# Every result agrees with `math.sqrt()` to within a few units in the 16th significant digit, which is about the best that double-precision floats can do.

# %% [markdown]
# ## Summary
#
# * **Newton's method** computes square root of $x$ quickly by repeatedly averaging a guess with $x/\text{guess}$.
# * **Test the extremes.** Very small, very large, zero, negative and special values often reveal bugs that ordinary inputs hide.
# * **Use relative tolerances** when numbers can span many orders of magnitude, and remember that floating-point numbers have limited range and precision.
# * **Modular code** (small functions that each do one thing) made the fix a one-function change.
# * **Recursion** is a different way to express repetition, and can be powerful for certain problems, but Python is not designed for deep recursion.
# * **Always make sure loops terminate**, for example with an iteration cap.

# %% [markdown] id="69w782e0QiN3"
# ## References
#
# The example in this notebook is taken from the book SICP, a classic book on programming. The book has a modern adaptation in Python, [Composing Programs](https://composingprograms.com/). Reference links below.
#
# 1. Page 28, section 1.1.7 of [SICP](https://web.mit.edu/6.001/6.037/sicp.pdf)
# 2. Section 1.6 of [Composing Programs](https://composingprograms.com/3ed/higher-order-functions/#defining-functions-iii-nested-definitions)
#
# Both SICP and Composing Programs are excellent books for learning programming. The author of the Composing Programs book has a course based on the book, [CS 61A](https://cs61a.org/).

# %% [markdown]
#
