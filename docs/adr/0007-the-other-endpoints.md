# 7. What can't be repeated isn't

**Status:** accepted.

**Context.** Counting, models, batches and files use the same retries as messages. But creating a batch or uploading a file twice leaves two of them, and a batch costs money. The API has no key by which it would notice.

**Decision.**

- These two are tried again only after 429 and 529, when the API didn't take the request. After a lost connection, a timeout or any other 5xx, the caller gets the error and can look in the list. All other calls are repeatable.
- The results of a batch can be hundreds of megabytes. `batch_results` hands them over one by one. The code that cuts lines is pure and tested with a cut at every byte.
- One result that isn't readable ends the reading with `Garbled`; a kind we don't know is `Outcome.Other`.
- Lists give one page and where the next one begins. Files count pages in another way than models and batches; `Paging` hides that.
- An id is escaped before it goes into an address. An empty one is refused, because the address would then mean the whole list.
- Uploads are in memory: `http` takes a body only as a whole.

**Consequences.** There is no function that waits for a batch, since how long to wait is up to the program. `examples/review.blood` shows a loop.
