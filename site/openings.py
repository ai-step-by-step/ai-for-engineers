"""The first screen of each page of the guides: the topic, one sentence that says what it is, one that says why it matters, and the drawing of spheres.
The drawing has two scenes or more, and it says the same as the words. "scenes" is JavaScript: lists of bars [x, y, width, height], from 0 to 1, with the helpers of scenes.js. "shape" is its width / height."""


def o(title, what, why, drawing, scenes, shape=1.4):
    return {"title": title, "what": what, "why": why, "drawing": "Thousands of small spheres " + drawing, "scenes": scenes, "shape": shape}


L, W, T, R, A, E = "concepts/learning/", "concepts/language/", "concepts/transformers/", "architectures/rag/", "architectures/tool-agent/", "concepts/evaluation/"
DOTS = "[[.08,.8],[.2,.62],[.32,.72],[.44,.42],[.56,.5],[.7,.22],[.86,.26]].map(([x, y]) => [x, y, .07, .1])"
OPENINGS = {
    "guides.html": o("Guides", "To go deeper than the lessons.", "Six topics, with the numbers of tests that we ran. Open the one that you need today.",
        "gather in one block. Then it opens in six.", "[[[.2, .2, .6, .6]], R(6, i => [i % 3 * .36, Math.floor(i / 3) * .54, .28, .44])]"),

    # Learning
    L + "index.html": o("Learning", "A model learns from its own mistakes.", "It guesses, measures how wrong it is, and changes a little. You choose the examples and the measure, so you decide what it can learn.",
        "gather as seven points. Then a line passes between them.", f"[{DOTS}, [...{DOTS}, ...line(.02, .92, .98, .16, 30, .035)]]"),
    L + "neural-networks.html": o("Neurons", "Very small sums that work together.", "One of them can only draw a straight line. A row of them can bend it, and that is how a network learns a rule that has no formula.",
        "gather as a straight line. Then the line bends in several places.", "[line(.02, .9, .98, .1, 40, .05), [...line(.02, .88, .3, .2, 16, .05), ...line(.3, .2, .5, .7, 12, .05), ...line(.5, .7, .72, .12, 14, .05), ...line(.72, .12, .98, .84, 16, .05)]]"),
    L + "did-it-learn.html": o("Did it<br>learn?", "A good number can be only memory.", "A model can be right in all the examples that it saw, and fail with the first new one. Keep some examples apart before you believe it.",
        "gather in one large group. Then the group divides into three, and one of them stays far.", "[[[.1, .2, .8, .6]], [[0, .2, .46, .6], [.54, .2, .16, .6], [.84, .2, .16, .6]]]"),

    # Words
    W + "index.html": o("Tokens", "A model does not read words. It reads pieces.", "Your text is cut into tokens, and the model sees only their numbers. That decides what you pay, what fits, and why it counts letters badly.",
        "gather as three long lines of text. Then each line breaks into pieces.", "[[.98, .8, .9].map((w, i) => [0, .1 + i * .32, w, .17]), [[.2, .34, .12, .26], [.3, .1, .38], [.16, .22, .1, .34]].flatMap((l, i) => { let x = 0; return l.map(w => { const b = [x, .1 + i * .32, w * .94, .17]; x += w + .03; return b; }); })]"),
    W + "how-a-language-model-writes.html": o("The next<br>token", "It chooses one small piece, and starts again.", "Many pieces are possible each time. Temperature and top-p change how it chooses, and they do not check if the text is true.",
        "gather as five columns of almost the same height. Then one of them grows and the others go down.", "[[.62, .56, .5, .46, .42].map((h, i) => [i * .21, 1 - h, .15, h]), [1, .16, .1, .07, .05].map((h, i) => [i * .21, 1 - h, .15, h])]"),
    W + "embeddings.html": o("Embeddings", "Each text becomes a place on a map.", "Near means that two texts are used in similar ways. It does not mean that they say the same, and an opposite can be very near.",
        "are spread as single points. Then they gather in three groups.", "[[[.05,.1],[.3,.02],[.62,.12],[.9,.05],[.12,.42],[.42,.38],[.74,.46],[.96,.4],[.02,.8],[.32,.74],[.58,.86],[.86,.8]].map(([x, y]) => [x * .92, y * .9, .055, .08]), [[.08,.1],[.16,.06],[.12,.22],[.21,.17],[.66,.12],[.74,.05],[.72,.22],[.81,.16],[.4,.72],[.48,.66],[.46,.82],[.55,.76]].map(([x, y]) => [x, y, .055, .08])]"),
    W + "why-it-invents.html": o("Why it<br>invents", "It writes an answer also when it does not have one.", "To say nothing is not one of its options. The sentence sounds the same with a fact and without it, so your system has to know the difference.",
        "gather as a wall with a hole. Then the hole is full, and nothing shows that it was there.", "(() => { const w = f => R(20, i => f(i) && [(i % 5) * .2 + (Math.floor(i / 5) % 2) * .03, Math.floor(i / 5) * .25, .165, .19]); return [w(i => i !== 7 && i !== 12), w(() => true)]; })()"),
    W + "context-and-memory.html": o("Memory", "The model remembers nothing. Your code sends it all again.", "Each time that you make a conversation shorter, something is lost. You can choose what.",
        "gather as many lines of a conversation. Then only the last ones stay, inside a frame.", "(() => { const l = i => [i % 2 ? .3 : .06, .04 + i * .12, .6, .07]; return [R(8, l), [...R(3, i => l(i + 5)), ...frame(0, .56, 1, .44, .035)]]; })()"),

    # Transformers
    T + "index.html": o("Transformers", "What happens between your text and the next piece.", "The same few steps, repeated in many layers. If you know them, you know which part to change when an answer is bad.",
        "gather as a row of words. Then many layers stand on it.", "[R(6, i => [i * .17, .84, .13, .14]), [...R(6, i => [i * .17, .84, .13, .14]), ...R(7, i => [.02, .02 + i * .11, .94, .05])]]"),
    T + "from-text-to-assistant.html": o("From text to<br>assistant", "First it continues a text. Then it learns to answer.", "An assistant is a model that also learned from good answers. It learned their form, and that does not make them true.",
        "gather as the lines of one long text. Then the text divides into a question and an answer.", "[R(7, i => [0, .05 + i * .135, i === 6 ? .5 : .96, .07]), [[0, .04, .62, .34], [.34, .5, .64, .46]]]"),
    T + "long-contexts.html": o("Long<br>contexts", "More text in front of it is not more text used.", "A long context takes time and memory, and a model can miss a fact that is in the middle of it. Put less, and put it well.",
        "gather as a page full of lines. Then the lines in the middle become thin.", "[R(9, i => [.12, .02 + i * .11, .76, .07]), R(9, i => i < 2 || i > 6 ? [.12, .02 + i * .11, .76, .07] : [.12, .045 + i * .11, .76, .016, .5])]", 1.1),
    T + "types-of-transformers.html": o("Three<br>types", "One writes, one searches, and one puts in order.", "The parts inside are almost the same. What changes is which words each word can see, and what comes out at the end.",
        "gather as a staircase, where each row sees only what came before. Then as a full square, where each row sees everything.", "[R(36, i => i % 6 <= Math.floor(i / 6) && [i % 6 * .17, Math.floor(i / 6) * .17, .125, .125]), R(36, i => [i % 6 * .17, Math.floor(i / 6) * .17, .125, .125])]", 1),
    T + "create-a-small-one.html": o("Train<br>one", "Hide the next word, guess it, and correct a little.", "Do it many times, and a model appears. Making a very small one shows why it can sound right before it is right.",
        "gather as a high column. Then as steps that go down.", "[[[0, 0, .12, 1]], [1, .72, .5, .34, .23, .15, .1].map((h, i) => [i * .145, 1 - h, .115, h])]"),
    T + "use-adapt-or-train.html": o("Use, adapt,<br>or train", "Three ways to get the model that you need.", "Each one asks for more work than the one before. Try them in this order, and stop when one is good enough.",
        "gather as one large block. Then a small block joins it. Then only small pieces stay.", "[[[.14, .14, .72, .72]], [[.02, .14, .72, .72], [.8, .4, .18, .2]], R(25, i => [.1 + i % 5 * .17, .06 + Math.floor(i / 5) * .19, .09, .12])]"),

    # RAG
    R + "index.html": o("RAG", "Search the right text first. Then let the model read it.", "A model has not read your documents. With a search in front, it can answer from them, and only from what the search finds.",
        "gather as a wall of small pages. Then three of them come out, next to a large answer.", "[R(35, i => [i % 7 * .145, Math.floor(i / 7) * .2, .1, .15]), [...R(20, i => [i % 4 * .1, Math.floor(i / 4) * .2, .06, .14, .5]), ...R(3, i => [.46, .1 + i * .29, .13, .2]), [.68, .1, .32, .78]]]"),
    R + "extraction.html": o("Extraction", "Take the words out of a file, with what they mean.", "A PDF has letters and places, and no tables. If a number loses the name of its column here, a search may not bring it back.",
        "gather as a table with rows and columns. Then its cells fall into one long line.", "[R(20, i => [i % 4 * .26, Math.floor(i / 4) * .21, .2, i < 4 ? .13 : .07]), R(5, r => [0, .06 + r * .21, r === 4 ? .5 : .98, .06])]"),
    R + "chunks.html": o("Chunks", "A long document, cut into pieces that a search can find.", "The place of the cut decides what arrives together. Half of a rule looks like a complete rule, and nothing tells you.",
        "gather as one long page. Then the page opens into four pieces.", "[[[.2, 0, .6, 1]], [[.2, 0, .6, .15], [.2, .22, .6, .3], [.2, .59, .6, .1], [.2, .76, .6, .24]]]", 1),
    R + "embeddings.html": o("Embeddings", "The model that decides which texts look alike.", "Before any answer is written, it chooses what the assistant will read. Test it with the languages and the words of your people.",
        "gather as a question and a line of texts. Then three texts come near the question.", "[[[0, .36, .2, .28], ...R(8, i => [.42 + i % 4 * .15, .12 + Math.floor(i / 4) * .5, .1, .24])], [[0, .36, .2, .28], ...R(3, i => [.27, .08 + i * .32, .13, .22]), ...R(5, i => [.72 + i % 2 * .15, .04 + Math.floor(i / 2) * .34, .1, .22])]]"),
    R + "search.html": o("Search", "By the exact code, by the words, or by the meaning.", "Each way finds something that the others miss. The kind of question decides which one you need.",
        "gather as a magnifying glass. Then it moves over three lines of text.", "(() => { const g = x => [...ring(x, .36, .32), ...line(x + .17, .62, x + .36, .96, 14, .08)]; return [g(.3), [...g(.6), [0, .12, .3, .08], [0, .32, .24, .08], [0, .52, .3, .08]]]; })()"),
    R + "answers.html": o("Answers", "Show where each sentence comes from.", "A wrong answer sounds like a right one. With the page next to it, a person can see the difference, and code can check a part of it.",
        "gather as an answer alone. Then a page appears next to it, with a line that joins them.", "[[[.3, .2, .44, .1], [.3, .4, .44, .1], [.3, .6, .3, .1]], [[0, .2, .4, .1], [0, .4, .4, .1], [0, .6, .28, .1], [.42, .43, .16, .04], ...frame(.6, 0, .4, 1, .04), [.68, .4, .24, .1], [.68, .18, .24, .04], [.68, .68, .24, .04]]]"),
    R + "testing.html": o("Testing", "Real questions, and a number for each kind of failure.", "One total can hide that something got worse. Compare question by question, and find the part that failed.",
        "gather as a full board of questions. Then some of them are missing.", "(() => { const g = f => R(30, i => f(i) && [i % 6 * .17, Math.floor(i / 6) * .2, .125, .14]); return [g(() => true), g(i => ![3, 8, 13, 16, 22, 27].includes(i))]; })()"),
    R + "storage.html": o("Storage", "The assistant searches in a copy, and copies get old.", "Somebody corrects a rule at ten in the morning. Until the copy knows it, the answer is the old rule, and no error appears.",
        "gather as two equal lists. Then one line of the first list changes, and the second does not.", "(() => { const l = (x, w) => w.map((k, i) => [x, .04 + i * .19, k, .12]), a = [.4, .3, .4, .34, .4]; return [[...l(0, a), ...l(.58, a)], [...l(0, [.4, .3, .12, .34, .4]), ...l(.58, a)]]; })()"),
    R + "conversation.html": o("And that<br>one?", "A short question needs the ones before it.", "“And at midnight?” is clear for a person who was listening. The search was not there, so somebody has to put the topic back.",
        "gather as a small message alone. Then a larger one joins it.", "[[[.36, .56, .3, .2]], [[0, .08, .74, .34], [.7, .56, .3, .2], [.5, .44, .05, .2], [.5, .62, .18, .06]]]"),
    R + "real-use.html": o("Real use", "It gets better when a person looks at what failed.", "Each repair can break something that worked. Keep the questions of your people, and compare the lists before you publish.",
        "gather as a line that goes up, with one fall. Then the fall is repaired and another one appears.", "[[...line(0, .9, .4, .5, 16, .05), ...line(.4, .5, .52, .84, 9, .05), ...line(.52, .84, 1, .1, 22, .05)], [...line(0, .9, .66, .3, 26, .05), ...line(.66, .3, .78, .66, 9, .05), ...line(.78, .66, 1, .1, 14, .05)]]"),
    R + "permissions.html": o("Permissions", "What a person may not read must not reach the model.", "A model does not know who asks, and everything in front of it can end in the answer. Put the filter in the search.",
        "gather as an open lock. Then the lock closes.", "(() => { const lock = y => [[.18, .46, .64, .5], ...ring(.5, y, .27, { from: -.25, to: .25, wide: 1, t: .09 }), [.18, y, .09, .46 - y > 0 ? .46 - y : .02], ...(y > .25 ? [[.73, y, .09, .46 - y]] : [])]; return [lock(.2), lock(.34)]; })()", 1),
    R + "re-ranking.html": o("Re-ranking", "A second model puts the first results in order again.", "It can repair the order, and it can break it. In one of our tests it helped, and in the other it made things worse.",
        "gather as seven bars without order. Then the longest goes to the top.", "(() => { const b = l => l.map((w, i) => [0, i * .145, w, .1]); return [b([.5, .2, .8, .35, 1, .62, .28]), b([1, .8, .62, .5, .35, .28, .2])]; })()"),
    R + "operation.html": o("Operation", "See that it fails before your people do.", "An assistant that fails gives no error. It gives an answer. So you need signals that look at the answers, and a name next to each one.",
        "gather as a flat line. Then the line has a pulse.", "[line(0, .5, 1, .5, 44, .05), [...line(0, .5, .3, .5, 14, .05), ...line(.3, .5, .4, .1, 10, .05), ...line(.4, .1, .54, .92, 16, .05), ...line(.54, .92, .64, .5, 10, .05), ...line(.64, .5, 1, .5, 16, .05)]]"),

    # Agents
    A + "index.html": o("Agents", "A model that chooses the next step.", "It can ask for any tool. Your code decides if the tool runs, so the limits are in the code and not in the prompt.",
        "gather as an open circle. Then the circle closes around a center.", "[ring(.5, .5, .46, { to: .72, t: .09 }), [...ring(.5, .5, .46, { t: .09, n: 60 }), [.4, .36, .2, .28]]]"),
    A + "designing-tools.html": o("Tools", "What a tool returns is what the model can use.", "A number without its unit, or an error without a reason, can become a wrong answer. Look at the tool before you write a longer prompt.",
        "gather as two pieces that do not fit. Then they fit.", "[[[0, .2, .36, .6], [.36, .4, .1, .2], [.64, .2, .36, .16], [.64, .64, .36, .16], [.78, .36, .22, .28]], [[.06, .2, .38, .6], [.44, .4, .12, .2], [.48, .2, .42, .16], [.48, .64, .42, .16], [.6, .36, .3, .28]]]"),
    A + "prompt-injection.html": o("Prompt<br>injection", "A text can carry an order, and the model may obey.", "Nobody can promise that it will always say no. What you can do is limit what happens after it says yes.",
        "gather as the lines of a message, with a block hidden between them. Then walls stand around the block.", "[[[0, .06, .9, .08], [0, .26, .7, .08], [.3, .44, .4, .2], [0, .74, .84, .08], [0, .92, .6, .08]], [[.4, .4, .2, .2], ...frame(.24, .18, .52, .64, .06), ...frame(.08, 0, .84, 1, .06)]]"),
    A + "evaluating-an-agent.html": o("Test<br>an agent", "Look at what it did, and not only at what it says.", "An agent can say “done” and have done nothing. Compare its record with what had to happen, and then read the words.",
        "gather as two equal records. Then one line of the second is different.", "(() => { const l = (x, w) => w.map((k, i) => [x, .06 + i * .24, k, .14]), a = [.4, .4, .4, .4]; return [[...l(0, a), ...l(.56, a)], [...l(0, a), ...l(.56, [.4, .4, .14, .4])]]; })()"),
    A + "workflow-or-agent.html": o("Workflow<br>or agent", "Who decides the next step: your code, or the model?", "Freedom is useful when nobody can write the steps before. In the other cases, it is one more thing to test.",
        "gather as four steps in a line. Then the steps form a circle.", "[[...R(4, i => [i * .275, .38, .17, .24]), ...R(3, i => [.17 + i * .275, .48, .105, .04])], [...ring(.5, .5, .4, { t: .04, n: 60 }), [.42, 0, .16, .2], [.76, .4, .16, .2], [.42, .8, .16, .2], [.08, .4, .16, .2]]]"),
    A + "state-and-resumption.html": o("Stop and<br>continue", "Save each step, and give each action a key.", "A computer stops in the worst moment: after the refund, and before the note that says it. If the service accepts keys, it is made once.",
        "gather as a line that breaks in the middle. Then the line continues to the end.", "[[[0, .42, .4, .16], [0, .3, .1, .4], [.3, .3, .1, .4]], [[0, .42, 1, .16], [0, .3, .1, .4], [.3, .3, .1, .4], [.6, .3, .1, .4], [.9, .3, .1, .4]]]"),
    A + "several-agents.html": o("Several<br>agents", "Each time that work changes hands, something can be lost.", "More agents can find more when the parts are independent. When one needs what another knows, begin with one.",
        "gather as one large block. Then it divides into four, joined by thin lines.", "[[[.22, .14, .56, .72]], [[0, 0, .3, .36], [.7, 0, .3, .36], [0, .64, .3, .36], [.7, .64, .3, .36], [.3, .16, .4, .03], [.3, .8, .4, .03], [.14, .36, .025, .28], [.84, .36, .025, .28]]]"),
    A + "create-your-own.html": o("Make<br>yours", "A small agent begins with a sheet and five answers.", "What it does, what it touches, where it stops, who continues, and how you know that it works. If one is empty, people can find it before you do.",
        "gather as an empty sheet. Then five lines fill it.", "[frame(.12, 0, .76, 1, .05), [...frame(.12, 0, .76, 1, .05), ...R(5, i => [.24, .13 + i * .16, .08, .09]), ...[.42, .3, .44, .26, .38].map((w, i) => [.38, .14 + i * .16, w, .07])]]", .9),
    A + "in-production.html": o("In<br>production", "What it needs before real people use it.", "A yes that waits until tomorrow, a service that does not answer, a budget, and a switch that stops everything. Prepare them before the first day.",
        "gather as a switch that is off. Then the switch is on.", "(() => { const s = x => [...ring(.26, .5, .4, { from: .5, to: 1, wide: 1.7, t: .07, n: 34 }), ...ring(.74, .5, .4, { from: 0, to: .5, wide: 1.7, t: .07, n: 34 }), [.26, .065, .48, .07], [.26, .865, .48, .07], ...R(5, i => [x - .11 + Math.abs(i - 2) * .018, .26 + i * .1, .22 - Math.abs(i - 2) * .036, .1])]; return [s(.28), s(.72)]; })()", 1.7),

    # Evaluation
    E + "index.html": o("Better,<br>or luck?", "A result moves also when nothing has changed.", "With few tests, a good day looks like a better version. Know how much is luck before you decide.",
        "gather as eight columns. Then their heights change, and it is the same system.", "(() => { const c = l => l.map((h, i) => [i * .128, 1 - h, .09, h]); return [c([.7, .9, .8, .6, .95, .75, .85, .7]), c([.9, .65, .85, .95, .7, .9, .6, .8])]; })()"),
    E + "a-model-as-a-judge.html": o("A model<br>as a judge", "It can read a thousand answers, and it also makes mistakes.", "Before you trust its marks, compare them with the ones of people, and count apart the two ways to be wrong.",
        "gather as a scale that leans to one side. Then the scale is level.", "(() => { const s = d => [[.47, .1, .06, .84], [.3, .9, .4, .07], ...line(.1, .22 + d, .9, .22 - d, 30, .05), [0, .5 + d, .26, .08], [.74, .5 - d, .26, .08], ...line(.13, .24 + d, .13, .5 + d, 8, .025), ...line(.87, .24 - d, .87, .5 - d, 8, .025)]; return [s(.12), s(0)]; })()"),
    E + "observing-an-ai-system.html": o("Observe", "It can be wrong without any error.", "The service answers, the graph is flat, and the answer is false. Decide what to record and who reads it, before you need it.",
        "gather as a row of equal columns. Then one of them is empty, and only its outline shows it.", "[R(7, i => [i * .147, .3, .1, .7]), [...R(7, i => i !== 4 && [i * .147, .3, .1, .7]), ...frame(.588, .3, .1, .7, .018)]]"),
}
