# Marketing budget allocator

Where should the next euro of acquisition go? A small model that splits a budget across channels by **marginal** cost per customer, not average, and holds back money that would not pay for itself.

**All data is synthetic and the business is fictional.**

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/escobarmvictoria-spec/marketing-budget-allocator/blob/main/demo.ipynb)

## How it works

1. **Lifetime value:** discounted contribution per customer, using margin and churn.
2. **Response curves:** for channels with weekly history, fit `customers = a * spend ^ b`, so each extra euro buys less.
3. **Capped channels:** referral and affiliate have a fixed cost per customer and a volume ceiling.
4. **Allocation:** each 5k block goes to the channel with the best LTV / marginal CAC, only while that ratio is at least 1.2.

## Run it

```
pip install numpy
python model.py
python model.py --set churn=0.45
```

## Base case

```
Lifetime value per customer: EUR 352

channel        spend  customers  avg CAC  next block CAC
search       165,000        602      274             294
social             0          0        -             461
referral      75,000        800       94     cap reached
affiliate    100,000        500      200     cap reached

Not spent (held back until tests justify it): EUR 160,000
```

## Limits

- The curves are correlational: they do not prove incrementality. A holdout test should come before scaling.
- No seasonality, and results outside the observed spend range are extrapolation.

Built with Claude.
