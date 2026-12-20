# Persian readability examples

Use the relevant example to judge the flow of a passage. Keep actual
English terms visible while reading. Apply the document's own terminology
decisions. Inline code below represents a single LTR run.

## G1 — Tutorial with an embedded example

> اگر `client` هنگام دسترسی به یک `URI` با یکی از این خطاها روبه‌رو شود،
> برنامه باید صفحهٔ مربوط به همان خطا را نمایش دهد. برای مثال، اگر
> `file` روی `server` نباشد، کد خطا `404` است.
> برنامه `error page` را مستقیماً برای `client` نمی‌فرستد.
> در عوض، برای `URI` جدید یک `request` تازه می‌فرستد.

Keep the example outside the condition so the reader reaches the main verb early.

## G2 — API reference

> اگر مقدار آرگومان `None` باشد، تابع خطای `ValueError` می‌دهد.

Keep the condition and result together. Use a short Persian noun to
clarify what a code identifier denotes when the source supplies that role.

## G3 — Scientific uncertainty

Source: The difference may depend on sample size. Whether the effect
persists is still unknown.

> این تفاوت ممکن است به اندازهٔ نمونه بستگی داشته باشد. هنوز مشخص نیست
> که این اثر ماندگار است یا خیر.

The first claim is tentative. The second leaves persistence unresolved.

## G4 — A noun chain hiding the action

Source: We evaluated how reducing sample size affected the accuracy of the estimates.

Heavy: «ارزیابی تأثیر کاهش اندازهٔ نمونه بر دقت برآوردها را انجام دادیم.»

> بررسی کردیم که با کاهش اندازهٔ نمونه، دقت برآوردها چه تغییری می‌کند.

Keep the authors as actors. The source gives no direction of change.

## G5 — Ambiguous pronoun

Source: We compared the new method with the previous one. The new method
was faster but less accurate.

Ambiguous: «روش جدید را با روش قبلی مقایسه کردیم. این روش سریع‌تر بود، اما دقت کمتری داشت.»

> روش جدید را با روش قبلی مقایسه کردیم. روش جدید سریع‌تر بود، اما دقت کمتری داشت.

Repeat the noun when two possible antecedents compete. If the English
itself is ambiguous, do not invent a referent.

## G6 — Shared condition

Source: At low temperatures, the reaction slows down and may stop entirely.

> در دماهای پایین، سرعت واکنش کم می‌شود و ممکن است واکنش کاملاً متوقف شود.

The temperature condition governs both results. Only the second is uncertain.

## G7 — Reference with locked technical names

> اگر کلید پیدا نشود، تابع کد `404` را برمی‌گرداند.
> سپس یک `request` تازه می‌فرستد و `callback` را فراخوانی می‌کند.

Use a shared subject where the actor is clear. Follow the source for
whether subsequent actions are conditional.
