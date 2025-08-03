This constructs a matching between FRAC and NCES data using LLM-based entity resolution.

Basically it constructs a vector in some latent space for each entity in both datasets, and then finds the closest
vector in the FRAC dataset for each entity in the NCES dataset.

To run the main matching script (you don't need to do this, the results are checked in to git):

```bash
uv run matching.py
```

On my machine (M1 Macbook Pro) this takes about 10 minutes to run, your mileage may vary. It might also be possible to
speed this up, probably significant overhead in each call to the transformer.

If you have an OpenAI API key, you can specify it in the `OPENAI_API_KEY` environment variable, and use

```bash
uv run matching.py --openai_model=gpt-4.1-nano-2025-04-14
```

This takes a while (particularly on the california dataset) but might provide better results? If you did the batching
thing
I describe in "improvements" below, you could probably do this in a single API call and it would be a lot faster. Or you
could probably do an asyncio thing.

Running on Alabama + Alaska + Arizona + Arkansas + California cost less than 10 cents in API tokens using the gpt-4.1-nano model.


This will create CSV files in the `mappings` or `mappings_openai` directory that contain the matches between FRAC and NCES data. These files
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

# Improvements

It would be good to have a way to validate the quality of the matches.
I think the best way to do this is to ask an LLM "are these two entities the same?", probably using the OpenAI API with
structured output. Or use the Anthropic API so we get opinions from two models.

Computing the results by district is quite slow, it would be better if we computed the embeddings for the whole
dataframe in one API call and then did the matching by district. You would want to look at how LinkTransformer
implements "merge" and either modify the existing code to take existing embeddings, or call the "second half" of `merge`
yourself.