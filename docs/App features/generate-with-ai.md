---
title: "Generate text, images, video, and speech"
excerpt: "Use your business's Volt balance to generate content, track jobs, and deliver private files to buyers."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use `env.AI` in server-side Worker code or `this.env.AI` in the main `App` Durable Object during an HTTP request. Scalev handles provider credentials. You can use the same code in Apps AI and in an app you build with Git and the CLI.

For example, you can sell a product photo. Keep the creative instructions on the server. Verify that the buyer owns a paid order, submit a job for that order item, and let the buyer return later to collect the photo. You set the price the buyer pays. Scalev charges your business for generation.

For a complete delivery flow, follow [Generate a product video from a photo](/docs/generate-a-product-video). It covers a quote, a reference image, an automatic callback, and a private download.

## Try a sample

Run the local server from your app folder.

```shell
scalev apps dev
```

Use this handler inside an `App` class for a local test. The sample check keeps the example limited to the local server and private editor.

```js
async fetch() {
  const ai = this.env.AI
  if (!(await ai.models()).sample) return new Response("Use a local sample", { status: 403 })
  const job = await ai.text({
    model: "deepseek",
    prompt: "Write a short coffee ad in Indonesian."
  })
  return Response.json(await ai.jobs.get(job.id))
}
```

Local development, the private editor, and hosted Preview with paid AI off return sample jobs with `sample: true` and `chargedVolt: 0`. Use a placeholder for sample media. Paid media jobs return file keys. Production returns `ai_disabled` until you enable paid AI there.

## Set spending limits

Open your app’s **AI** tab. Enable paid AI for **Preview** or **Production**, set optional Volt limits, and save that environment. The tab shows spending, reservations and reset times for each environment. Each environment has its own management permission and starts with paid AI off. Deploy an updated Preview and publish it when you're ready to use the binding on an existing app. Publishing promotes your code. Your settings and files stay in each environment.

- Each environment shares one daily limit and one monthly limit across its four generation types. You can set either, both, or leave both blank. A blank limit allows spending up to the available balance and any other applicable limit.
- Anyone who can deploy code to an enabled environment can use its budget. This includes code deployed through automatic Preview updates. With both fields blank, spending can use future top-ups, including Auto Charge.
- Daily usage resets at 07:00 WIB. Monthly usage resets at 07:00 WIB on the first day of the month. Each job counts toward the period when Scalev accepted it. Changing a limit affects new jobs.

## Choose a model and options

Choose the model in your server code on each call. Pass the model ID in `model`. Two calls in the same app can choose different models for the same task. Each choice applies to that request only.

Use the hosted catalog to find the IDs available for a given generation type. Each entry includes its supported fields, option schema, and schema version.

```js
const { models } = await env.AI.models()
const imageModels = models.filter(({ kind }) => kind === "image")
```

Use the same model ID when you quote, submit, and retry a job. Calls that omit `model` use the original model for that generation type, listed below.

Each function accepts an options object. All four accept `model`, `modelOptions`, `quoteId` and `idempotencyKey`. Use the current model's schema for `modelOptions`. A validation error includes `code: "invalid_option"`, the field, and supported values.

| Function | Main options | Model-specific options |
| --- | --- | --- |
| `text` | Supply `prompt` or `messages` with `role` and `content`. Set `maxTokens` from 1 to 8,192. | `deepseek` accepts `reasoning` of `none`, `low`, `high`, or `max`. |
| `image` | Supply `prompt`, optional `width` and `height` of 512 or 1,024 pixels, and up to four `references`. | `flux-2-klein-4b` accepts `guidance` from 1 to 10. |
| `video` | Supply `prompt`, `duration` of 4, 6, or 8 seconds, `resolution` of `720p` or `1080p`, and up to one reference. | `veo-3.1-fast` accepts `aspectRatio` of `16:9` or `9:16` and an `audio` boolean. |
| `audio` | Supply the spoken `text`, `language` of `id` or `en`, a `voice`, and MP3 `format`. | `eleven-flash-v2-5` accepts `speed` from 0.7 to 1.2. |

```js
const copy = await env.AI.text({
  model: "deepseek",
  prompt: "Write one headline for a new coffee roast.",
  maxTokens: 100,
  modelOptions: { reasoning: "low" },
  idempotencyKey: "campaign:42:headline:1"
})

const clip = await env.AI.video({
  model: "veo-3.1-fast",
  prompt: "Move slowly around the coffee bag.",
  references: [{ url: "https://example.com/coffee.jpg" }],
  duration: 6, resolution: "720p",
  modelOptions: { aspectRatio: "9:16", audio: false },
  idempotencyKey: "campaign:42:clip:1"
})

const voice = await env.AI.audio({
  model: "eleven-flash-v2-5",
  text: "Temukan rasa baru di setiap cangkir.",
  language: "id", voice: "JBFqnCBsd6RMkjVDRZzb",
  format: "mp3_44100_128", modelOptions: { speed: 1 },
  idempotencyKey: "campaign:42:voice:1"
})
```

The other voice ID is `EXAVITQu4vr4xnSDxMaL`. Use `mp3_22050_32` for smaller audio files. Replace the example URL with a direct public HTTPS image URL. Each reference can also be a private `{ key }` in the current environment's `FILES`. Use JPEG, PNG, or WebP images up to 5 MiB and 2,048 pixels on each side. Scalev takes a temporary copy when it accepts the job.

## Quote and submit a product photo

In this example, `order` comes from your server after buyer and payment checks. Use a stable key for the order item and version. A retry with the same inputs and key returns the same job. Use a new version for a new purchase. Changing the inputs while reusing a key returns `idempotency_conflict`.

```js
const options = {
  model: "flux-2-klein-4b",
  prompt: "Show the product on a pale stone surface in morning light.",
  references: [{ key: order.photoKey }],
  width: 1024, height: 1024,
  idempotencyKey: `order:${order.itemId}:photo:v1`
}
const quote = await env.AI.quote("image", options)
if (!Number.isSafeInteger(order.budgetVolt) || quote.maximumVolt > order.budgetVolt) {
  throw new Error("Review the budget")
}
const job = await env.AI.image({ ...options, quoteId: quote.quoteId })
if (job.sample) return Response.json({ sample: true })
await saveJobForOrder(order.itemId, job.id)
```

A quote locks the price terms for five minutes for the same app, environment, and inputs. Request a fresh quote after `invalid_quote`. Each paid job reserves its maximum in whole Volt against the wallet and limits. Check for `insufficient_volt` and `limit_reached` before promising delivery.

Scalev converts the generation cost to rupiah at the configured exchange rate, adds 20%, then rounds each successful generation up to a whole Volt, with a minimum of 1 Volt. Three images priced at 1.20 Volt each after markup cost 6 Volt together. Scalev verifies the result, debits the final amount once, and releases the reservation automatically. A failed generation costs 0 Volt. For `veo-3.1-fast`, duration, resolution, and audio determine the price. The video price includes the reference image. [File storage and hosting usage](/docs/apps-hosting-billing) are separate.

## Deliver the result

Check `await env.AI.jobs.get(order.jobId)` for `queued`, `running`, `completed`, or `failed`. Read `reservedVolt`, `chargedVolt`, and `failure` on the job. Save completed text from `output.text` in your own database within 24 hours. Generated media stays in [private file storage](/docs/store-app-files) until your app deletes it. Code rollback preserves the files.

```js
// Look up the order for the signed-in buyer on every download.
const result = await env.AI.jobs.get(order.jobId)
if (result.sample || result.status !== "completed") {
  return Response.json({ sample: !!result.sample, status: result.status })
}
const file = await env.FILES.get(result.output.key)
if (!file) return new Response("Photo removed", { status: 410 })
return new Response(file.body, {
  headers: { "Content-Type": result.output.contentType, "Cache-Control": "private, no-store" }
})
```

For automatic updates, export a callback from the Worker module. The callback runs on the current release in the same environment. Delivery retries reuse `event.id`. Use the job ID as your unique fulfillment key across callbacks and status checks. Both paths can reach your app at the same time.

```js
export async function onAIEvent(event, env) {
  if (event.type === "generation.completed") {
    await markReadyOnce(event.data.id, event.data.output)
  } else if (event.type === "generation.failed") {
    await recordFailureOnce(event.data.id, event.data.failure)
  }
}
```

Implement the order and fulfillment helpers in your app. Scalev settles each job before it delivers the callback. You can close the browser and check the result later. Status checks and callback retries cost zero additional generation Volt.

## Generate artwork while editing

Ask Apps AI or Studio AI for one to four images. Review the descriptions, references, model, dimensions, and maximum Volt amount. Choose to generate, edit the request, or cancel. Every new paid request requires confirmation. These charges belong to the editor and use the business wallet separately from hosted budgets.

Studio AI saves approved images to business media. Apps AI saves them to Preview. Use the Preview file key in the draft, then explicitly copy the image when you want it in Production.

```shell
scalev apps files copy-to-production "$FILE_KEY" --json
```
