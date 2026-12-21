---
title: "Generate a product video from a photo"
excerpt: "Quote a four-second clip in Volt, follow the job, and deliver the video to the buyer who ordered it."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

A buyer orders a short video of their product. Your app uses their photo as a reference, keeps the creative instructions on the server, and lets the buyer return later for a private download. Scalev settles the job against your business's Volt balance automatically.

## Before you start

Use a [Worker app](/docs/apps-runtime) with an authenticated buyer and a paid order. Save a JPEG, PNG, or WebP photo in [FILES](/docs/store-app-files) in the environment where you will run the job. Use an image up to 5 MiB with each side at most 2,048 pixels.

The examples are server helpers. In your routes, authenticate the buyer and load the order item from your database on each request. Verify payment and ownership. Use the stored `itemId`, `photoKey`, and `budgetVolt`, the maximum whole Volt your business approves for this item. Rate-limit submissions.

## 1. Quote and submit the video

Call `submitVideo` from your order handler with `env` in a Worker or `this.env` in the main `App`. Choose the model on this call. Use [the model catalog](/docs/generate-with-ai#choose-a-model-and-options) to check the supported options.

```js
async function submitVideo(env, order) {
  if (order.jobId) return env.AI.jobs.get(order.jobId)

  const options = {
    model: "veo-3.1-fast",
    prompt: "Move slowly toward the espresso cup as steam rises. Keep the cup and tabletop consistent with the photo.",
    references: [{ key: order.photoKey }],
    duration: 4,
    resolution: "720p",
    modelOptions: { aspectRatio: "16:9", audio: false },
    idempotencyKey: `order:${order.itemId}:video:v1`
  }

  const quote = await env.AI.quote("video", options)
  if (!Number.isSafeInteger(order.budgetVolt) || quote.maximumVolt > order.budgetVolt) {
    throw new Error("Review the video budget")
  }
  return env.AI.video({ ...options, quoteId: quote.quoteId })
}
```

If `job.sample` is true, show a placeholder. For a paid job, store the returned `job.id` on the order item in [SQLite](/docs/apps-database) and return its status to the buyer. Keep the inputs and key stable across retries. If your server loses the response, resubmit the same request to recover the same job. Use a new version only for a separately approved generation.

For a public reference, replace the `references` value with `[{ url: order.publicPhotoUrl }]`. Use a direct HTTPS image URL. For this model the video price includes the reference.

## 2. Record the automatic callback

Export `onAIEvent` at the top level of your Worker module. This example writes one private receipt per video. Repeated deliveries overwrite the same receipt. Use the job ID to associate it with the order even if the callback arrives before your order update.

```js
export async function onAIEvent(event, env) {
  const job = event.data
  if (job.kind !== "video") return
  const receipt = {
    eventId: event.id,
    type: event.type,
    status: job.status,
    chargedVolt: job.chargedVolt
  }
  await env.FILES.put(`video-receipts/${job.id}.json`, JSON.stringify(receipt))
}
```

You receive `generation.completed` or `generation.failed` after Scalev settles the job. You can also poll `env.AI.jobs.get(jobId)` directly. If you send buyers a notification, record it once per job across both paths.

## 3. Deliver the buyer's video

Call this helper from an authenticated download route. Always use the job ID stored on the buyer's order. The buyer can return while the job is running or after it finishes.

```js
async function downloadVideo(env, order) {
  if (!order.jobId) return new Response("Start the video first", { status: 404 })
  const job = await env.AI.jobs.get(order.jobId)
  if (job.sample) return Response.json({ sample: true })
  if (job.status === "failed") return Response.json({ status: job.status })
  if (job.status !== "completed") {
    return Response.json({ status: job.status }, { status: 202 })
  }

  const file = await env.FILES.get(job.output.key)
  if (!file) return new Response("Video removed", { status: 410 })
  return new Response(file.body, {
    headers: {
      "Content-Type": job.output.contentType,
      "Cache-Control": "private, no-store"
    }
  })
}
```

The video stays in this environment's `FILES` until your app deletes it. Apply your retention policy to both videos and receipts.

## 4. Verify the flow in Preview

1. Run `scalev apps dev` or open the private editor. Confirm that a sample shows a placeholder and costs zero Volt.
2. Update **Preview**. On the **AI** tab, review the daily and monthly limits for **Preview**. Enable paid AI there when you approve the cost. Use a test order with a photo in Preview storage.
3. Submit the order once. While the job is `queued` or `running`, check `reservedVolt`. Close the buyer's page and return later.
4. Confirm that the completed job has `reservedVolt: 0` and a single charge in `chargedVolt`. Check the receipt and play the four-second video. A failed job releases its reservation at zero charge.
5. Repeat the request for that order item. Check that the job ID and charge stay the same.

Publish the reviewed Preview when you are ready. Set up paid AI and file access separately in **Production**.
