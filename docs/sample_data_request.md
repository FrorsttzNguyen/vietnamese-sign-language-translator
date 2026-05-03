# Sample Data Request

Use this document to prepare local samples for planning and implementation.

## Lightweight Files To Share First

Send all lightweight label/metadata files:

- CSV label files.
- XLSX summary files.
- Gloss vocabulary files.
- Train/validation/test split files if available.
- Any README or column description from the dataset.

These files are useful because they reveal the real schema and naming conventions.

## Video Samples

For the first local MVP planning pass, provide 6 to 10 short videos.

Choose samples like this:

- 2 easy, clear videos with short sentences.
- 2 medium videos with normal sentence length.
- 1 to 2 difficult videos with motion blur, unusual signer, or lower confidence.
- 1 video with fingerspelling if the dataset includes it.
- 1 video where the current model predicts poorly, if known.

Preferred video length:

```text
2 to 10 seconds each
```

Preferred formats:

```text
.mp4 or .mov
```

Put them in:

```text
data/samples/videos/
```

Do not add private/raw full dataset videos to git.

Put lightweight sample labels or manifests in:

```text
data/samples/labels/
```

## For Each Video

If possible, provide a small CSV row or note with:

- `sample_id`
- `video_filename`
- expected Vietnamese sentence
- gloss sequence if available
- signer ID if public/non-private
- split name if known
- notes such as fingerspelling, hard sample, bad lighting

Suggested manifest format:

```csv
sample_id,video_filename,expected_text,gloss_sequence,split,notes
sample_001,sample_001.mp4,Tôi muốn học lập trình.,TOI MUON HOC LAP_TRINH,test,clear short sample
```

## Minimum Useful Sample Set

The minimum useful set is:

```text
1 CSV label file
3 short videos
3 expected output sentences
```

The better planning set is:

```text
all label CSV/XLSX files
6 to 10 short videos
matching expected sentences
one known hard/failure case
```
