This constructs a matching between FRAC and NCES data using LLM-based entity resolution.

Basically it constructs a vector in some latent space for each entity in both datasets, and then finds the closest
vector in the FRAC dataset for each entity in the NCES dataset.

To run the main matching script (you don't need to do this, the results are checked in to git):

```bash
uv run matching.py
```

On my machine (M1 Macbook Pro) this takes about 10 minutes to run, your mileage may vary. It might also be possible to
speed this up, probably significant overhead in each call to the transformer.

This will create CSV files in the `mappings` directory that contain the matches between FRAC and NCES data. These files
are checked in to git so you shouldn't actually need to run the script.

- `mappings/district` contains mappings between district names
- `mappings/school` contains mappings between school names. These are calculated by doing a full match between (
  district,
  school) pairs in FRAC and NCES data.
- `mappings/school_by_district` also contains mappings between school names, but this time the match is done by first
  matching districts and then matching schools within those districts.

In each dataset, the `score` column denotes the cosine similarity between the embeddings of the matched entities.
You can't interpret this score as a probability and it doesn't have a particular statistical meaning as far as i know,
but generally higher scores indicate better matches.

