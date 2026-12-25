# Nearest neighbour with min-max scaling

Given a list of existing elements described by a few numeric attributes, find the
element most similar to a new one. Attributes are scaled to the same range first, so a
large-valued attribute cannot drown out a small one.

## Example

`elements.csv` holds 10 elements with three attributes: `length`, `popularity`, `age`.

```bash
python nearest_neighbor.py                     # new element: length 42, popularity 7, age 0
python nearest_neighbor.py --new 42,7,0 --k 3  # three closest
```

```
New element: {'length': 42.0, 'popularity': 7.0, 'age': 0.0}
1. distance 0.332  {'length': 44.0, 'popularity': 10.0, 'age': 0.0}
2. distance 0.363  {'length': 38.0, 'popularity': 9.0, 'age': 1.0}
3. distance 0.453  {'length': 41.0, 'popularity': 3.0, 'age': 2.0}
```

Use your own data with `--data path.csv`. The first row is the header; the new element
gives its values in the same column order.

## How it works

1. **Scale.** Each attribute is min-max scaled with the minimum and maximum of the
   existing elements: `(x - min) / (max - min)`, so every value lands in [0, 1].
2. **Scale the new element with the same ranges.** Its values are not used to set the
   ranges, so the comparison stays fair.
3. **Distance.** Euclidean distance in the scaled space.
4. **Rank.** Return the `k` closest elements, nearest first.

## Notes

- A new element whose value lies outside the existing range gets a scaled value below 0 or
  above 1. That is expected; the distance still ranks correctly.
- An attribute that is constant across the data cannot be scaled and raises an error.
- The method has no learned parameters. It is exact, and its cost grows linearly with the
  number of elements.
