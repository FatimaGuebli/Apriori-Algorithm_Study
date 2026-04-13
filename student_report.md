# Apriori Algorithm Project

## 1. Introduction

This project is about association rule mining using the Apriori algorithm. The main idea of Apriori is to discover which items appear together frequently in the same transaction. This type of analysis is often used in market basket analysis, where we try to understand customer buying patterns in a supermarket.

At the beginning, my idea was simply to remove small transactions before running Apriori. After feedback from the teacher, I understood that this elimination step should not be done randomly. Before removing any data, it is better to calculate some descriptive statistics such as the mean, median, minimum, maximum, and quartiles. These values help describe the dataset first, then justify the threshold used for filtering.

## 2. Project Objective

The goal of this project was to:

- implement Apriori in Python,
- load and process the `supermarket.arff` dataset,
- run the standard Apriori algorithm,
- calculate descriptive statistics before filtering,
- remove small transactions using a threshold based on statistics,
- compare the execution time before and after filtering.

So the project is not only about Apriori itself, but also about using simple statistics before preprocessing the data.

## 3. Tools Used

The project was completed with:

- Python
- `apyori` library
- `time` module for timing
- `statistics` module for descriptive statistics
- a manually parsed ARFF dataset

## 4. Description of the Dataset

The dataset used in this project is `supermarket.arff`. It is a supermarket transaction dataset stored in ARFF format.

In this dataset:

- each row represents one supermarket transaction,
- most columns represent items or product departments,
- the value `t` means the item is present in the basket,
- the value `?` means the item is absent,
- the last column is `total`, which contains labels such as `low` and `high`.

This means the dataset is a transaction table where each customer basket is represented by many item columns.

Examples of item or department names in the dataset include:

- bread and cake
- tea
- biscuits
- canned vegetables
- coffee
- soft drinks
- cheese
- milk-cream
- beef
- fruit
- vegetables

For this project, the `total` column was ignored because it is not an item bought by the customer. Only the actual item columns were used to build transactions.

From the dataset used in the program:

- relation name: `supermarket`
- number of rows: 4627
- number of columns: 217
- number of item columns used for Apriori: 216

## 5. Method Used

The main data mining method used in this project is the **Apriori algorithm**.

Apriori is an association rule mining algorithm. It finds frequent itemsets first, then it builds rules from them. A rule can be something like:

`bread and cake -> milk-cream`

This means that when one item appears, another item often appears with it.

The program uses the `apriori()` function from the `apyori` library. The main parameters used were:

- minimum support = 0.02
- minimum confidence = 0.30
- minimum lift = 1.00
- maximum rule length = 3

To keep the comparison fair, the code converts the support fraction into an absolute support count. This way, after filtering, the improved version still uses the same minimum number of real occurrences as the baseline version.

## 6. Why Statistics Should Be Calculated Before Elimination

This is the part the teacher was pointing to.

In general, before eliminating rows from a dataset, it is better to understand how the data is distributed. If the threshold is chosen without checking the data first, the filtering can become arbitrary.

Useful statistics in this situation are:

- minimum: the smallest transaction size,
- maximum: the biggest transaction size,
- mean: the average transaction size,
- median: the middle transaction size,
- Q1: the lower quartile,
- Q3: the upper quartile,
- standard deviation: how spread out the transaction sizes are.

These values help answer questions like:

- what is a normal transaction size,
- what is considered a small transaction,
- whether the chosen threshold is too weak or too aggressive.

So instead of saying "I removed rows smaller than 18 because I wanted to", it is better to say "I first studied the transaction sizes, then I used the median as a threshold because it represents the center of the dataset."

## 7. What Was Done in the Code

The code was updated so that it now:

1. loads the ARFF file,
2. converts the rows into transactions,
3. calculates descriptive statistics of transaction sizes,
4. chooses a filtering threshold from statistics,
5. runs baseline Apriori,
6. filters small transactions,
7. runs Apriori again on the filtered dataset,
8. compares rule count and execution time.

The code can use different threshold choices:

- `median`
- `q1`
- `mean`
- or a manual number

The default choice is now `median`.

## 8. Our Dataset Case

For the `supermarket.arff` dataset, the transaction-size statistics were:

- minimum = 1
- mean = 18.54
- median = 18
- Q1 = 13
- Q3 = 23
- maximum = 48
- standard deviation = 7.42

These values show that:

- the typical basket in this dataset is around 18 items,
- half of the transactions contain fewer than 18 items and half contain more,
- the lower quartile is 13, so 25% of transactions have 13 items or less,
- the dataset has a fairly wide spread, because baskets range from 1 item to 48 items.

Because of this, using the median as a threshold means we keep transactions with 18 items or more. In this dataset, that is a reasonable and explainable choice because the threshold comes from the actual center of the data, not from guessing.

## 9. Results for Our Dataset

With the median-based threshold:

- rows before filtering: 4627
- rows after filtering: 2370
- rows removed: 2257
- percentage removed: 48.78%

Rule counts:

- baseline Apriori: 47,714 rules
- improved Apriori after filtering: 45,348 rules

To get more stable timing values, the program was run three times. The average results were:

- average baseline time: 16.95 seconds
- average improved time: 11.76 seconds
- average time saved: 5.20 seconds

This means the filtered version was about **30.66% faster** on average.

## 10. Discussion

From a general point of view, the improvement is useful because it reduces the size of the dataset before Apriori starts. When there are fewer transactions, the algorithm has less work to do.

From our dataset case, using the median gave a noticeable reduction in time. However, it also reduced the number of rules. This is normal, because once some transactions are removed, some patterns will no longer appear often enough.

So there is a trade-off:

- better speed,
- but fewer rules.

This is why descriptive statistics are important. They help choose a threshold that is justified and easy to explain.

## 11. Conclusion

In conclusion, this project used the Apriori algorithm to mine association rules from the `supermarket.arff` dataset. The important improvement in the final version was not changing Apriori itself, but calculating statistics first and then filtering transactions based on a statistical threshold.

The teacher's comment about calculating the median and similar values was correct, because filtering should be based on data analysis, not on a random choice. In this project, the code now calculates mean, median, quartiles, and other values before elimination, and it uses the median as the default threshold.

For our dataset, this approach was successful because it made the execution faster while still keeping a large number of rules.

## 12. Future Work

This project could be improved later by:

- comparing median-based filtering with Q1-based filtering,
- testing the method on other datasets,
- saving the discovered rules to a file,
- comparing Apriori with FP-Growth,
- drawing graphs to visualize the transaction-size distribution before filtering.
