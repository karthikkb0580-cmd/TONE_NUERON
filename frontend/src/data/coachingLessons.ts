import type { CoachingLanguage } from "./coachingLanguages";

export type LessonQuestion = {
    context: string;
    prompt: string;
    options: string[];
    correctIndex: number;
    explanation: string;
    isCulturalUnderstanding: boolean;
};

export type CoachingLesson = {
    id: string;
    number: number;
    unit: number;
    unitTitle: string;
    title: string;
    subtitle: string;
    focus: "blunt" | "vague" | "blame" | "dismissive" | "opening" | "culture";
    xp: number;
    offset: "center" | "left" | "right";
    mascotTip: string;
};

const UNIT_TITLES: Record<number, string> = {
    1: "Unit 1 · First Impressions & Everyday Clarity",
    2: "Unit 2 · Emails, Follow-Ups & Deadlines",
    3: "Unit 3 · Meetings, Collaboration & Active Respect",
    4: "Unit 4 · Feedback, Disagreements & Problem-Solving",
    5: "Unit 5 · Cross-Cultural Mastery & Executive Presence"
};

const LESSON_SPECS: Array<{
    title: string;
    subtitle: string;
    focus: CoachingLesson["focus"];
    mascotTip: string;
}> = [
    // Unit 1 (1–10)
    { title: "Warm Greetings", subtitle: "Open with respect and ease", focus: "opening", mascotTip: "A warm first line sets the tone for the whole conversation!" },
    { title: "Softening Bluntness", subtitle: "Turn demands into clear asks", focus: "blunt", mascotTip: "Kind urgency gets faster results than harsh commands." },
    { title: "Clear First Requests", subtitle: "Name the exact task and time", focus: "vague", mascotTip: "Specific asks save everyone back-and-forth!" },
    { title: "Respectful Titles", subtitle: "Match formality to your client", focus: "culture", mascotTip: "Getting formality right builds instant trust." },
    { title: "Concise Introductions", subtitle: "Share who you are smoothly", focus: "opening", mascotTip: "Lead with purpose so people lean in right away." },
    { title: "Active Respect", subtitle: "Drop dismissive filler words", focus: "dismissive", mascotTip: "Small words show people you value their time." },
    { title: "Polite Clarifying", subtitle: "Ask without sounding impatient", focus: "vague", mascotTip: "Curiosity feels welcoming, never interrogating." },
    { title: "Calm Tone in Chat", subtitle: "Keep short pings friendly", focus: "blunt", mascotTip: "Short text can read colder than you mean — soften it lightly." },
    { title: "Blame-Free Check-ins", subtitle: "Check status without pointing", focus: "blame", mascotTip: "Focus on unblocking progress, not assigning fault." },
    { title: "First-Impression Recap", subtitle: "Close unit 1 with poise", focus: "culture", mascotTip: "You've got the essentials — let's lock them in!" },

    // Unit 2 (11–20)
    { title: "Email Subject Lines", subtitle: "Clear, polite, action-ready", focus: "opening", mascotTip: "Good subjects help busy clients reply faster." },
    { title: "Gentle Follow-Ups", subtitle: "Nudge without nagging", focus: "blunt", mascotTip: "Assume good intent when checking back in." },
    { title: "Setting Clear Deadlines", subtitle: "Pair dates with context", focus: "vague", mascotTip: "Dates land better when people know why they matter." },
    { title: "Saying No Gracefully", subtitle: "Protect focus with warmth", focus: "dismissive", mascotTip: "Offer a clear alternative whenever you decline." },
    { title: "Email Sign-Offs", subtitle: "Leave a polished final note", focus: "culture", mascotTip: "The closing line is what readers remember." },
    { title: "Chasing Approvals", subtitle: "Keep projects moving politely", focus: "blunt", mascotTip: "Tie reminders to the shared outcome." },
    { title: "Attaching Documents", subtitle: "Summarize before linking", focus: "vague", mascotTip: "Tell them what to look at and by when." },
    { title: "Handling Delays", subtitle: "Own slips calmly & early", focus: "blame", mascotTip: "Early transparency builds far more trust than excuses." },
    { title: "Scheduling Across Zones", subtitle: "Respect local work hours", focus: "culture", mascotTip: "Flexible options show genuine consideration." },
    { title: "Escalating Tactfully", subtitle: "Raise urgency without panic", focus: "dismissive", mascotTip: "Calm clarity rallies help faster than alarm." },

    // Unit 3 (21–30)
    { title: "Opening a Meeting", subtitle: "Welcome & frame the goal", focus: "opening", mascotTip: "Set the mood in the first 30 seconds!" },
    { title: "Interrupting Politely", subtitle: "Join in without talking over", focus: "dismissive", mascotTip: "Acknowledge the speaker before adding your view." },
    { title: "Asking Great Questions", subtitle: "Unlock honest insights", focus: "vague", mascotTip: "Open questions invite richer answers." },
    { title: "Reading Silence", subtitle: "Respect thoughtful pauses", focus: "culture", mascotTip: "Quiet moments often mean careful thinking." },
    { title: "Handling Late Arrivals", subtitle: "Welcome calmly, stay focused", focus: "blunt", mascotTip: "Skip sarcasm — jump straight to inclusion." },
    { title: "Sharing Airtime", subtitle: "Draw out quieter voices", focus: "dismissive", mascotTip: "Great teams make space for every perspective." },
    { title: "Summarizing Decisions", subtitle: "Confirm who does what next", focus: "vague", mascotTip: "A crisp recap prevents misunderstandings." },
    { title: "Repairing Tension", subtitle: "Reset the room smoothly", focus: "blame", mascotTip: "Calm acknowledgment defuses awkward moments fast." },
    { title: "Meeting Close-Outs", subtitle: "End on time with energy", focus: "opening", mascotTip: "Appreciation + next steps = great ending." },
    { title: "Client Call Etiquette", subtitle: "Blend warmth and structure", focus: "culture", mascotTip: "Match your client's pace and formality." },

    // Unit 4 (31–40)
    { title: "Blame-Free Postmortems", subtitle: "Fix systems, not people", focus: "blame", mascotTip: "Safety turns mistakes into smarter habits." },
    { title: "Constructive Code Reviews", subtitle: "Critique work, respect craft", focus: "blunt", mascotTip: "Frame suggestions around shared quality." },
    { title: "Disagreeing with Seniors", subtitle: "Share risks respectfully", focus: "culture", mascotTip: "Respectful honesty makes leaders value you more." },
    { title: "Receiving Hard Feedback", subtitle: "Respond without defensiveness", focus: "dismissive", mascotTip: "Curiosity turns tough notes into real growth." },
    { title: "Clarifying Scope Creep", subtitle: "Align priorities calmly", focus: "vague", mascotTip: "Show trade-offs clearly instead of snapping." },
    { title: "Resolving Misunderstandings", subtitle: "Reset intent gently", focus: "blame", mascotTip: "Own your part in the confusion first." },
    { title: "Tough Trade-Offs", subtitle: "Explain options objectively", focus: "opening", mascotTip: "Facts + empathy make hard calls easier." },
    { title: "Giving Praise Well", subtitle: "Be specific and genuine", focus: "dismissive", mascotTip: "Name the exact action that helped." },
    { title: "Negotiating Timelines", subtitle: "Find win-win agreements", focus: "blunt", mascotTip: "Collaborate on solutions instead of ultimatums." },
    { title: "Conflict De-escalation", subtitle: "Bring heat back to calm", focus: "culture", mascotTip: "Slow your pace and validate first." },

    // Unit 5 (41–50)
    { title: "Executive Summaries", subtitle: "Lead with crisp impact", focus: "opening", mascotTip: "Headline first, details right behind!" },
    { title: "Direct vs. Indirect Ears", subtitle: "Decode subtle client signals", focus: "culture", mascotTip: "Listen for what's implied, not just spoken." },
    { title: "Protecting Dignity", subtitle: "Deliver tough news privately", focus: "blame", mascotTip: "Private candor builds lasting loyalty." },
    { title: "High-Stakes Pitches", subtitle: "Confident, never pushy", focus: "opening", mascotTip: "Pause after big numbers so they land." },
    { title: "Cross-Border Negotiations", subtitle: "Honor local decision styles", focus: "culture", mascotTip: "Patience beats pressure across borders." },
    { title: "Delegating Clearly", subtitle: "Empower with exact context", focus: "vague", mascotTip: "Clarity prevents micromanagement." },
    { title: "Crisis Updates", subtitle: "Steady, honest, actionable", focus: "blunt", mascotTip: "State facts, impact, and next update time." },
    { title: "Inclusive Leadership", subtitle: "Bridge styles across teams", focus: "dismissive", mascotTip: "Adaptability is a superpower on global teams." },
    { title: "Building Long-Term Trust", subtitle: "Turn clients into partners", focus: "culture", mascotTip: "Consistent kindness compounds over time." },
    { title: "Global Tone Mastery", subtitle: "Capstone challenge with NEMU", focus: "culture", mascotTip: "Final lesson — show off everything you've mastered!" }
];

const OFFSET_PATTERN: Array<CoachingLesson["offset"]> = [
    "center",
    "right",
    "center",
    "left"
];

export const COACHING_LESSONS: CoachingLesson[] = LESSON_SPECS.map((spec, idx) => {
    const number = idx + 1;
    const unit = Math.floor(idx / 10) + 1;
    return {
        id: `lesson-${number}`,
        number,
        unit,
        unitTitle: UNIT_TITLES[unit],
        title: spec.title,
        subtitle: spec.subtitle,
        focus: spec.focus,
        xp: 20 + unit * 5,
        offset: OFFSET_PATTERN[idx % OFFSET_PATTERN.length],
        mascotTip: spec.mascotTip
    };
});

export const UNIT_GROUPS = [1, 2, 3, 4, 5].map(unit => ({
    unit,
    title: UNIT_TITLES[unit],
    lessons: COACHING_LESSONS.filter(l => l.unit === unit)
}));

type ScenarioTemplate = {
    context: string;
    prompt: string;
    good: string;
    bad1: string;
    bad2: string;
    explanation: string;
};

function rotateOptions(
    good: string,
    bad1: string,
    bad2: string,
    seed: number
): { options: string[]; correctIndex: number } {
    const slot = Math.abs(seed) % 3;
    if (slot === 0) return { options: [good, bad1, bad2], correctIndex: 0 };
    if (slot === 1) return { options: [bad1, good, bad2], correctIndex: 1 };
    return { options: [bad1, bad2, good], correctIndex: 2 };
}

function scenarioBankForTarget(target: CoachingLanguage, lessonTitle: string): ScenarioTemplate[] {
    const c = target.country;
    const l = target.language;
    const p0 = target.keyPhrases[0];
    const p1 = target.keyPhrases[1] ?? p0;
    const p2 = target.keyPhrases[2] ?? p0;

    return [
        {
            context: `${lessonTitle} · Approaching a client in ${c}`,
            prompt: `For "${p0.situation}" with a ${l}-speaking client, which message works best?`,
            good: p0.prefer,
            bad1: p0.avoid,
            bad2: "Handle this right away and don't keep us waiting.",
            explanation: p0.note
        },
        {
            context: `Writing an email opening for ${c}`,
            prompt: `Which opening fits ${l} workplace expectations best?`,
            good: target.emailOpening,
            bad1: "Quick thing — need this fixed ASAP.",
            bad2: "Did you read my last email yet?",
            explanation: `Formality norm in ${c}: ${target.formality}.`
        },
        {
            context: `Closing an email with a ${c} stakeholder`,
            prompt: "Which sign-off leaves the most respectful impression?",
            good: target.emailClosing,
            bad1: "Thx, bye.",
            bad2: "Reply fast.",
            explanation: "A polished closing reinforces professionalism and warmth."
        },
        {
            context: `${lessonTitle} · ${c} office scenario`,
            prompt: `When handling "${p1.situation}", which line lands most positively?`,
            good: p1.prefer,
            bad1: p1.avoid,
            bad2: "Whatever works for you, just don't bother me.",
            explanation: p1.note
        },
        {
            context: `Directness check for ${c}`,
            prompt: `Which phrasing aligns with ${c}'s style (${target.directness})?`,
            good: p2.prefer,
            bad1: p2.avoid,
            bad2: "You missed the point completely — read it again.",
            explanation: p2.note
        },
        {
            context: `Deadline reminder in ${c}`,
            prompt: "You need a draft by Friday without sounding pushy. Which works best?",
            good: "Could we confirm Friday as the target so both teams stay aligned on launch?",
            bad1: "Send it by Friday. No excuses.",
            bad2: "As I already said twice, Friday is the deadline.",
            explanation: "Pairing a deadline with shared context removes friction."
        },
        {
            context: `Clarifying a vague task`,
            prompt: 'Instead of "Can you handle that thing soon?", what is clearest?',
            good: "Could you review section 2 of the proposal and share comments by Thursday at 3 PM?",
            bad1: "Please look at that file sometime.",
            bad2: "Let me know about things when you can.",
            explanation: "Exact item + action + deadline removes guesswork."
        },
        {
            context: `Blame-free issue update`,
            prompt: "A deployment error delayed the client demo. How should you frame it?",
            good: "We spotted a bug during checks and are rolling out a fix now — next update in 30 minutes.",
            bad1: "The engineering team forgot to test properly.",
            bad2: "This delay is someone else's mistake.",
            explanation: "Owning the fix calmly builds far more trust than assigning blame."
        },
        {
            context: `Meeting check-in · ${c}`,
            prompt: "A client joins a call five minutes late. Which reply preserves warmth?",
            good: "Glad you could make it — let's do a quick 30-second recap so we dive right in.",
            bad1: "Great timing.",
            bad2: "We already waited too long for you.",
            explanation: "Welcoming warmly skips sarcasm and keeps momentum high."
        },
        {
            context: `Polite disagreement`,
            prompt: "You see a risk in a client's proposed timeline. Which sounds best?",
            good: "I appreciate that goal — one risk I'd flag is testing time. Could we explore two options?",
            bad1: "That plan won't work at all.",
            bad2: "You clearly haven't thought about QA.",
            explanation: "Appreciation + objective risk keeps collaboration constructive."
        },
        {
            context: `Declining an urgent request`,
            prompt: "You're fully booked today. Which decline protects goodwill?",
            good: "My calendar is full today, so I'd love to give this proper attention tomorrow morning.",
            bad1: "Impossible. Not my problem.",
            bad2: "Why didn't you ask earlier?",
            explanation: "Offering a realistic alternative shows care and reliability."
        },
        {
            context: `Post-meeting recap`,
            prompt: "Which closing note helps everyone stay aligned?",
            good: "Thanks everyone! Recap: Anna owns slides (Tue), Ravi confirms QA (Wed), review Thu 10 AM.",
            bad1: "Great chat, we'll figure it out.",
            bad2: "Just remember what we talked about.",
            explanation: "Clear ownership and dates prevent drift across time zones."
        },
        {
            context: `Handling tough feedback`,
            prompt: "A stakeholder suggests big edits to your draft. What's the strongest reply?",
            good: "Thank you for the thoughtful notes — could we align on the top two changes first?",
            bad1: "You're changing everything for no reason.",
            bad2: "Fine, whatever you want.",
            explanation: "Curiosity and prioritization keep the project calm and high quality."
        },
        {
            context: `Office etiquette check · ${c}`,
            prompt: `Which habit best reflects ${c}'s office norms?`,
            good: target.officeRules[0],
            bad1: "Skip agendas and improvise late to calls.",
            bad2: "Send all-caps urgent messages after midnight.",
            explanation: `Key rule in ${c}: ${target.officeRules[0]}`
        },
        {
            context: `Respecting work boundaries · ${c}`,
            prompt: `Which approach best honors ${c} workplace respect?`,
            good: target.officeRules[1],
            bad1: "Pressure stakeholders publicly to reply immediately.",
            bad2: "Ignore local time zones and holidays.",
            explanation: `Key rule in ${c}: ${target.officeRules[1]}`
        },
        {
            context: `Team recognition`,
            prompt: "How do you thank a colleague so it feels meaningful?",
            good: "Thanks for tightening the client deck yesterday — it made our pitch much clearer.",
            bad1: "Cool.",
            bad2: "You finally got it done.",
            explanation: "Specific praise reinforces the exact behavior that helped."
        },
        {
            context: `Checking understanding`,
            prompt: "You want to be sure instructions were clear across languages. What's best?",
            good: "Let's quickly recap the next two steps together to make sure I explained everything clearly.",
            bad1: "Did you fail to understand me?",
            bad2: "Just read it properly this time.",
            explanation: "Taking shared ownership keeps dignity intact."
        }
    ];
}

/**
 * Deterministically builds EXACTLY 20 questions for a given lesson and client language.
 * - Q6, Q12, Q18 (indices 5, 11, 17) are ALWAYS "Cultural Understanding of the People" questions.
 * - All other 17 questions are workplace communication & tone scenarios tailored to the lesson & client country.
 */
export function buildLessonQuestions(
    lesson: CoachingLesson,
    targetLang: CoachingLanguage
): LessonQuestion[] {
    const scenarios = scenarioBankForTarget(targetLang, lesson.title);
    const cultural = targetLang.culturalUnderstanding;
    const questions: LessonQuestion[] = [];

    let scenarioCursor = (lesson.number * 3) % scenarios.length;
    let culturalCursor = lesson.number % cultural.length;

    for (let i = 0; i < 20; i++) {
        const questionNumber = i + 1;
        const isSixth = questionNumber % 6 === 0; // Q6, Q12, Q18

        if (isSixth) {
            const cq = cultural[culturalCursor % cultural.length];
            culturalCursor++;
            const rotated = rotateOptions(
                cq.options[cq.correctIndex],
                cq.options[(cq.correctIndex + 1) % 3],
                cq.options[(cq.correctIndex + 2) % 3],
                lesson.number + i
            );
            questions.push({
                context: `Understanding people in ${targetLang.country} · Q${questionNumber}`,
                prompt: cq.prompt,
                options: rotated.options,
                correctIndex: rotated.correctIndex,
                explanation: cq.explanation,
                isCulturalUnderstanding: true
            });
        } else {
            const st = scenarios[scenarioCursor % scenarios.length];
            scenarioCursor++;
            const rotated = rotateOptions(
                st.good,
                st.bad1,
                st.bad2,
                lesson.number * 7 + i
            );
            questions.push({
                context: `${st.context} · Q${questionNumber}`,
                prompt: st.prompt,
                options: rotated.options,
                correctIndex: rotated.correctIndex,
                explanation: st.explanation,
                isCulturalUnderstanding: false
            });
        }
    }

    return questions;
}
