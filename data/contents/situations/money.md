# money: invoices, prices, refunds

243 principles, 161 lines, 153 examples. Full entry: `python3 scripts/search.py P0123`. More: `uv run scripts/search.py "the situation" --moment money`

## Rules (read these first)

- **07.1** Ask about an invoice, don't dispute it. You may be missing a fact, and a question lets them correct it without losing face. Real thanks for the work, two figures side by ... - `chapters/07-money-negotiation.md` lines 10-14
- **07.3** Name one exact number, as your own fact. "Our budget is 6,400" can't be argued with; "this is above the market" can. Give it a short reason and real arithmetic; never ... - `chapters/07-money-negotiation.md` lines 19-21
- **07.4** Judge neither their price nor your own offer. People refuse good deals that feel insulting, and "a very fair offer" tells them that disagreeing is unfair. Show how you ... - `chapters/07-money-negotiation.md` lines 22-25
- **07.8** Don't split the difference by reflex. Half of what you need may solve nothing. First ask what each side needs the money or the date for; trade if the answers differ. ... - `chapters/07-money-negotiation.md` lines 39-41
- **07.10** Chase money with facts and an easy way to pay. Politeness removes their excuse to refuse. First mail: invoice number, amount, due date, "if it's already on its way, tell ... - `chapters/07-money-negotiation.md` lines 47-52
- **07.2** Put an outside standard next to every figure you ask for. People defer to it more easily than to your wish, and can show it to their boss. Attach one or two comparables, ... - `chapters/07-money-negotiation.md` lines 15-18
- **07.5** Say why they would want this. Before sending, finish the sentence "they'd say yes because...". Look for what is cheap for you and useful for them: fast or full ... - `chapters/07-money-negotiation.md` lines 26-29
- **07.7** Answer a bad offer with a question, not with a counter-number. Otherwise you accept their starting point. Thank them, then ask one thing: what the figure is based on, or ... - `chapters/07-money-negotiation.md` lines 34-38
- **07.13** Know your limit and your alternative; bluff about neither. Before drafting get three things from the user: the target, the walk-away point, and what he'll really do ... - `chapters/07-money-negotiation.md` lines 60-63

## Where in the books

- *Never Split the Difference*, CHAPTER 6 - BEND THEIR REALITY: `data/books/never-split-the-difference.md` lines 1794-2209
  - Do not split the difference out of habit; a halfway deal can be worse than either option or than no deal. (P1279, line 1840)
- *Never Split the Difference*, CHAPTER 9 - BARGAIN HARD: `data/books/never-split-the-difference.md` lines 2964-3405
  - Refuse a price with warmth: praise the thing, thank them for the step, say you are sorry, and state your limit without moving. (P1329, line 3006)
- *Getting to Yes*, Ten Questions People Ask About Getting to YES: `data/books/getting-to-yes.md` lines 1913-2300
  - Move from haggling to an outside standard, even if you each prefer a different one. (P0905, line 1939)
- *Getting to Yes*, 7 What If They Won’t Play?: `data/books/getting-to-yes.md` lines 1439-1700
  - Give pointed facts as questions, not statements. (P0865, line 1617)
- *Getting Past No*, REFRAME: `data/books/getting-past-no.md` lines 836-1155
  - Introduce solutions with 'What if ...?' (P0721, line 936)
- *Business Writing with Heart*, 12 - Say No Clearly and Courageously: `data/books/business-writing-with-heart.md` lines 3172-3499
  - Keep to the one purpose of the message: refuse or ask, but do not label, teach or shame. (P0104, line 3395)
- *Getting Past No*, BUILD THEM A GOLDEN BRIDGE: `data/books/getting-past-no.md` lines 1156-1383
  - Offer things that cost you little and matter a lot to them, and ask for the reverse. (P0746, line 1290)
- *Getting to Yes*, 5 Insist on Using Objective Criteria: `data/books/getting-to-yes.md` lines 1192-1339
  - Settle a real conflict of interests by a standard independent of both sides: market price, precedent, cost, professional norm, law. (P0844, line 1212)
- *Never Split the Difference*, CHAPTER 8 - GUARANTEE EXECUTION: `data/books/never-split-the-difference.md` lines 2536-2963
  - Raise an unpaid invoice at the moment the client asks for new work, showing willingness to help and asking how that can be done. (P1305, line 2652)
- *Business Writing with Heart*, 14 - Remind People Without Nagging or Whining: `data/books/business-writing-with-heart.md` lines 3687-3914
  - In a reminder, say what you have not received or look forward to, not what they have not done. (P0124, line 3747)
- *Getting Past No*, PREPARE, PREPARE, PREPARE: `data/books/getting-past-no.md` lines 238-367
  - Separate your position (what you say you want) from your interest (why you want it) by asking yourself 'why?', then rank the interests. (P0677, line 264)
- *HBR Guide to Better Business Writing*, Ease into bad news: `data/books/hbr-better-business-writing.md` lines 2338-2404
  - Put a refusal between genuine positive elements: good note, reason, what you can do. (P0994, line 2340)

## Examples

- E0113 (story; Complaint-letter guides) A passenger denied boarding for lack of a visa wrote to the cruise line's legal department, citing a decree that an AI tool had misapplied, and demanded over $16,000. Lesson: Confident accusations built on unchecked facts destroy credibility; verify before you claim.
- E0307 (story; Getting Past No) A small Texas city wants a big oil company to pay more local tax. The company has refused, but a referendum now lets the city annex the refinery land. Lesson: A model rung 3 message: recognition, the fact behind the concern, the legal option stated once, and a clear preference for a better way out.
- E0181 (before-after; Crucial Conversations) After their mother's death one sibling, who cared for her, wants compensation from the estate; the sister lives far away and sent money monthly. Lesson: Credit what they did, own what you never said, then keep the claim with 'I still think it is reasonable' and concrete items. The other side proposed the next step ...
- E0226 (before-after; Difficult Conversations) You receive an unexpectedly high and unclear draft invoice from an electrician who came quickly and did good work. Lesson: Both true halves are said, joined by "and", and money is raised as a question. The supplier can explain or correct it without being accused.
- E0285 (before-after; Getting Past No) A customer says that the price is too high. Lesson: Confirm the true part and add the reason with 'and'; the price stands without anyone being wrong.
- E0309 (before-after; Getting Past No) An employee wants a raise, and the boss says there is no money in the budget before she can ask. Lesson: 'But' against a no only hardens it. Granting the constraint and asking for a smaller thing gets the conversation that the raise depends on.
- E0372 (before-after; HBR Guide to Better Business Writing) A notice that monthly charges will fall. Lesson: Who does what for whom, when and why. Verbs in place of nouns turn an institution into a person.
- E0380 (before-after; HBR Guide to Better Business Writing) HR approves an award winner's travel during a spending freeze. Lesson: Same money, same limits. A yes given gladly earns goodwill, a grudging yes wastes it.
- E0401 (before-after; Деловая переписка (Telegram)) A customer asks a printing company for the maximum width and the price. Lesson: Facts in text, in the order asked, with the one exception that matters.
- E0449 (before-after; Magic Words) Two borrowers with identical finances ask strangers on a lending platform for $2,000 to fix a roof. Only the wording differs. Lesson: The writer of the first text is around 8 times more likely to default. The second gives cause, sum and payment record after one light positive line. Note that the source ...
- E0460 (before-after; Never Split the Difference) The Washington Redskins' finance office writes to forty season ticket holders who have not paid. The economy is bad and the team has played badly. Lesson: The debt stayed the same; the frame moved from 'pay us' to 'we value you, times are hard, let's work it out', which turned guilt into a solvable problem.
- E0477 (before-after; Never Split the Difference) Jerry is asked for his salary expectations in an interview at a New York financial firm. Lesson: Quote a market range instead of valuing yourself, or let them name the number first when you do not know the market.
- E0481 (before-after; Never Split the Difference) A small PR firm is owed more and more by a large corporate client, who keeps promising future work. The owner is afraid that a complaint will cost her the client. Lesson: A calm summary plus a request for help let the client see the problem and offer the fix. The accusation she feared stayed in her own head.
- E0764 (before-after; Деловая переписка (Telegram), pictures) Collecting money from colleagues for a birthday present. Lesson: Write dates in words with the weekday and put the action with amount and account in its own paragraph; do not make people decode.

## Principles

- P0444 (Difficult Conversations) Distrust your own estimate of what is fair when you have a stake: each side honestly values things in its own favour.
- P1208 (Magic Words) In messages about money, facts about the sum, its purpose and your payment record mark a reliable payer; pleading, hardship and promises mark a risky one.
- P1285 (Never Split the Difference) People will refuse a deal that is good for them if it feels unfair or insulting.
- P0106 (Business Writing with Heart) Make a refusal conditional: name exactly what must happen first and promise to act at once when it does.
- P0129 (Business Writing with Heart) When asking for late payment, offer a choice between two convenient ways forward.
- P0180 (Letters to His Son (letters on suaviter in modo)) Ask politely even for what is owed to you, so that your manner does not become their excuse to refuse.
- P0541 (Difficult Conversations) Say both the appreciation and the concern, joined by "and".
- P0680 (Getting Past No) Support a price or a demand with an independent standard, not with your own will.
- P0723 (Getting Past No) Answer an unreasonable demand by assuming they have good reasons and asking for them.
- P0844 (Getting to Yes) Settle a real conflict of interests by a standard independent of both sides: market price, precedent, cost, professional norm, law.
- P0846 (Getting to Yes) When you get a bare number, ask how they arrived at it, as if they too were looking for a fair one.
- P0898 (Getting to Yes) Meet an extreme figure with a request for its justification.
- P0928 (Getting to Yes) Split the difference only between figures that each rest on a legitimate standard.
- P1251 (Never Split the Difference) Write a payment reminder about the payer and their situation, not about you and your deadline.
- P1295 (Never Split the Difference) Give exact figures, not round ones, when a number is final.
- P1304 (Never Split the Difference) When someone expects you to carry on under impossible conditions, summarise the situation neutrally and ask how you are supposed to do that.
- P1305 (Never Split the Difference) Raise an unpaid invoice at the moment the client asks for new work, showing willingness to help and asking how that can be done.
- P1322 (Never Split the Difference) Never call your own offer 'very fair'.
- P1337 (Never Split the Difference) Answer an extreme opening number with a calm question, not with anger or your own maximum.
- P1346 (Never Split the Difference) Ask a landlord or supplier for a better price with prepared facts: your good record, comparable offers, and the cost to them of losing you.
- P1723 (Новые правила деловой переписки) If a price is too high, say what you are ready to pay and do not judge theirs.
- P2287 (The Power of a Positive No) Back a claim for payment with all the detailed data before naming the consequence of non-payment.
- P2629 (Setting the Table) If you cannot meet an agreed payment or term, say so openly beforehand and ask the other side's permission for another arrangement.
- P3202 (Thank You for Arguing (4th ed.)) Check the base of any percentage or 'cheaper' claim before you rely on it or accept it.
- P3870 (The Black Swan Group (YouTube)) State your limit as an exact figure with the short reason behind it.
- P4145 (Максим Ильяхов (YouTube): вебинар «Деловая переписка: базовые принципы») When a price is beyond you, state your budget as a neutral fact, do not judge their price, and say what you can offer.
- P4273 (Think Fast, Talk Smart (podcast)) Do not rush to split the difference; trade what each side values differently.
- P4310 (Think Fast, Talk Smart (podcast)) Fix three numbers before you negotiate: your alternative, your walk-away point and your optimistic target.
- P4313 (Think Fast, Talk Smart (podcast)) Negotiate the open points as one package, not one by one.
- P0210 (Complaint-letter guides) Ask for something proportionate: a corrected mistake or a documented loss, not a windfall.

## Lines

### English (130)

- L1615 How am I supposed to do that? (The price is above your budget and you want the seller's help.)
- L4116 to halt the rising crime rate (Asking residents or partners for a contribution.)
- L1618 How am I supposed to accept that? (They offer to pay only part of the agreed sum.)
- L1110 How did you arrive at that figure? (You receive a price, a fee or a settlement without an explanation.)
- L4192 Are you getting your money's worth? (Checking whether a price matches what is delivered.)
- L1616 How does this bill violate our agreement? (Someone disputes or cuts your invoice without giving reasons.)
- L1112 Whatever I’m entitled to under the policy. (They ask how much you want.)
- L1585 How can I come up with that kind of money? (a sum you really cannot pay)
- L1787 I’d like to visit about salary expectations. (Opening a pay conversation.)
- L3156 I will make all payments as they become due. (Promising to pay on time.)
- L3562 I know my value and want to discuss a raise. (You open a talk about your salary with your boss.)
- L1617 It seems that you feel my bill is not justified. (You guess that they think your invoice is too high, and you want that said ...)
- L4355 It seems like the value's just not there for you. (A client answers that your price is too high.)
- L4271 Receive a $250 security program at no cost to you. (You include something at no charge and want it to count in the negotiation.)
- L1619 AVOID: very fair => This is how I arrived at the number. How does it look to you?
- L2319 AVOID: remainder => rest
- L0760 AVOID: This is outrageous. => I’m grateful that you arrived so quickly and did such great work. And I’m confused by the invoice you sent. Can you walk me through it?
- L1584 AVOID: I'm worth $110,000. => At top places like X Corp., people in this job get between $130,000 and $170,000.
- L0707 AVOID: I think I deserve a raise => I’d like to explore whether a raise for me might make sense. From the information I have, I think I deserve one.
- L1575 AVOID: We just want what's fair. => The contract sets the fee at 450, and the invoice says 620. Could you tell me what the difference is for?

### Russian (29)

- L2585 Поскольку это моя вина, давай вычтем из моей оплаты. (Covering the cost of your own mistake)
- L2060 Вопрос только в бюджете. Перевод будет стоить 11 000 рублей. Можем ли мы это оплатить? (Asking to approve a cost as the only open point)
- L2238 Цена на системы зависит от объема поставки. Варианты цен и скидки — в приложенной смете. (Explaining why the attached estimate should be opened.)
- L3799 Понимаю, что вы ожидали совсем другую цену. Если это точно не подходит — никаких проблем. (Giving the other side the right to refuse a price)
- L2793 Система спишет 4000 рублей 31 июля. Пожалуйста, зарезервируйте эту сумму на расчетном счете. (Telling a client in chat about a coming automatic charge.)
- L2502 Ольга Викторовна, если вы оплатите счет до завтра, я получу бонус за месяц, и вы меня очень выручите (Asking about an unpaid invoice when you have a real personal reason)
- L2587 Хочу обсудить вопрос о моей зарплате. Было бы здорово созвониться, чтобы обсудить голосом. Когда вам удобно? (Opening a pay discussion with a boss)
- L2237 Для вашего запроса на 30 клиентов в пяти офисах подойдут пакеты «Дельта» за 1,2 млн рублей и «Сигма» за 2 млн. (Giving the price tied to the reader's own request.)
- L1365 Гравицапа будет стоить 100—150 КЦ, в зависимости от комплектации. Если вам нужно две гравицапы, можно будет сделать скидку (Fixing in writing a price named by phone.)
- L1990 Какой график оплаты вам подходит? Мы рекомендуем делать предоплату 40—50%, но вуз позволяет делать предоплату не менее 15%. (Asking neutrally how the other side wants to pay)
- L1344 Макс. ширина 186 см, погонны метр стоит 980 ₽, при заказе от 50 тысяч скидка 15%. Если нужна нарезка, то макс. ширина 180 см, цена та же. (Answering a question about price and limits.)
- L2255 Я уже оформила возврат. Деньги поступят на счет через 3—5 дней, в зависимости от банка. Если к пятнице денег не будет, сообщите мне, пожалуйста, я разберусь. (Confirming a refund)
- L2275 Ольга, это нам подходит! Я попрошу нашего ответственного секретаря Анну Лесных организовать для вас процесс оплаты. Она свяжется с вами, чтобы уточнить подробности. (Accepting a quote)
- L2243 Стоимость проекта составит от 1,2 до 2,0 млн рублей, в зависимости от системы распознавания сотрудников. В стоимость входит оборудование, выезды инженеров, подключение, обучение сотрудников. (Giving a price range neutrally)
- L4914 AVOID: прейскурант цен => прейскурант
- L4729 AVOID: Иван, это очень дорого. => К сожалению, наш бюджет намного скромнее.
- L3798 AVOID: Эта услуга стоит 500 тысяч рублей. => Услуга стоит 500 тысяч рублей. Я понимаю, что это в 10 раз больше названного вами бюджета...
- L4895 AVOID: расширить свою тематику за счет более полного освещения вопросов => расширить тематику и подробнее писать о ...
- L2795 AVOID: Обращаем внимание, что при недостатке средств услуга будет отключена. => Пожалуйста, зарезервируйте эту сумму на расчетном счете.
- L3373 AVOID: это в каждом случае оказывалось сопряженным с очень большими расходами => всякий раз ее прихоти обходились слишком дорого
