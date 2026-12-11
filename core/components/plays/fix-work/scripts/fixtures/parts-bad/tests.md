# What is wrong and what is right

## Wrong result 1
Wrong: a code entered twice is on the order twice.
Right: a code entered twice is on the order once.

## Wrong result 2
Wrong: the total drops twice for a code entered twice.
Right: the total drops once.

Existing test that expects the wrong result: discount::total_after_repeat asserts the total after a
repeated code is 80, the doubled discount.
