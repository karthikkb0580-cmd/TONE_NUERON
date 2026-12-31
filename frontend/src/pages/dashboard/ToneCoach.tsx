import { useEffect, useMemo, useState } from "react";
import { useOutletContext } from "react-router-dom";
import {
    GraduationCap,
    Brain,
    Trophy,
    Target,
    Flame,
    Heart,
    Zap,
    Check,
    Lock,
    Star,
    ArrowLeft,
    X,
    MessageSquare,
    Sparkles,
    Globe2,
    BookOpen,
    Building2,
    Users,
    ArrowRight
} from "lucide-react";
import type { WorkspaceContext } from "../../components/dashboard/DashboardLayout";
import {
    COACHING_LANGUAGES,
    getLanguageById
} from "../../data/coachingLanguages";
import {
    COACHING_LESSONS,
    UNIT_GROUPS,
    buildLessonQuestions,
    type CoachingLesson
} from "../../data/coachingLessons";

const PROGRESS_KEY = "nemu-normal-coach-progress";
const PROFILE_KEY = "nemu-normal-coach-profile";

type SavedProgress = {
    completedIds: string[];
    xp: number;
    streak: number;
};

type CoachSetup = {
    userRegion: string;
    userLanguageId: string;
    targetLanguageId: string;
};

function loadProgress(): SavedProgress {
    try {
        const raw = localStorage.getItem(PROGRESS_KEY);
        if (raw) {
            const parsed = JSON.parse(raw);
            if (Array.isArray(parsed?.completedIds)) {
                return {
                    completedIds: parsed.completedIds,
                    xp: Number(parsed.xp) || 0,
                    streak: Number(parsed.streak) || 1
                };
            }
        }
    } catch {
        // Ignore storage errors
    }
    return { completedIds: [], xp: 0, streak: 1 };
}

function loadSetup(): CoachSetup | null {
    try {
        const raw = localStorage.getItem(PROFILE_KEY);
        if (raw) {
            const parsed = JSON.parse(raw);
            if (
                typeof parsed?.userRegion === "string" &&
                typeof parsed?.userLanguageId === "string" &&
                typeof parsed?.targetLanguageId === "string"
            ) {
                return parsed as CoachSetup;
            }
        }
    } catch {
        // Ignore storage errors
    }
    return null;
}

const REGIONS = Array.from(
    new Set(COACHING_LANGUAGES.map(l => l.region))
);

export default function ToneCoach() {
    const { theme } = useOutletContext<WorkspaceContext>();
    const [view, setView] = useState<
        "hub" | "onboarding" | "guide" | "path" | "lesson"
    >("hub");

    const [progress, setProgress] = useState<SavedProgress>(loadProgress);
    const [setup, setSetup] = useState<CoachSetup | null>(loadSetup);

    // Draft fields for onboarding form
    const [draftRegion, setDraftRegion] = useState(
        () => setup?.userRegion || REGIONS[0]
    );
    const [draftUserLang, setDraftUserLang] = useState(
        () => setup?.userLanguageId || "en-us"
    );
    const [draftTargetLang, setDraftTargetLang] = useState(
        () => setup?.targetLanguageId || "ja-jp"
    );

    const [hearts, setHearts] = useState(5);
    const [activeLesson, setActiveLesson] = useState<CoachingLesson | null>(
        null
    );
    const [questionIndex, setQuestionIndex] = useState(0);
    const [selectedOption, setSelectedOption] = useState<number | null>(null);
    const [answerState, setAnswerState] = useState<
        "idle" | "correct" | "wrong"
    >("idle");
    const [showRulesBreak, setShowRulesBreak] = useState(false);
    const [lessonFinished, setLessonFinished] = useState(false);

    useEffect(() => {
        try {
            localStorage.setItem(PROGRESS_KEY, JSON.stringify(progress));
        } catch {
            // Ignore storage errors
        }
    }, [progress]);

    useEffect(() => {
        if (!setup) return;
        try {
            localStorage.setItem(PROFILE_KEY, JSON.stringify(setup));
        } catch {
            // Ignore storage errors
        }
    }, [setup]);

    const userLang = useMemo(
        () => getLanguageById(setup?.userLanguageId ?? draftUserLang),
        [setup?.userLanguageId, draftUserLang]
    );

    const targetLang = useMemo(
        () => getLanguageById(setup?.targetLanguageId ?? draftTargetLang),
        [setup?.targetLanguageId, draftTargetLang]
    );

    const lessonQuestions = useMemo(() => {
        if (!activeLesson) return [];
        return buildLessonQuestions(activeLesson, targetLang);
    }, [activeLesson, targetLang]);

    const currentQuestion = lessonQuestions[questionIndex] ?? null;

    const enterNormalCoaching = () => {
        if (setup) {
            setView("path");
        } else {
            setView("onboarding");
        }
    };

    const handleSaveSetup = (event: React.FormEvent) => {
        event.preventDefault();
        setSetup({
            userRegion: draftRegion,
            userLanguageId: draftUserLang,
            targetLanguageId: draftTargetLang
        });
        setView("guide");
    };

    const openLesson = (lesson: CoachingLesson) => {
        setActiveLesson(lesson);
        setQuestionIndex(0);
        setSelectedOption(null);
        setAnswerState("idle");
        setShowRulesBreak(false);
        setLessonFinished(false);
        setHearts(5);
        setView("lesson");
    };

    const handleCheck = () => {
        if (!currentQuestion || selectedOption === null) return;
        if (selectedOption === currentQuestion.correctIndex) {
            setAnswerState("correct");
        } else {
            setAnswerState("wrong");
            setHearts(prev => Math.max(0, prev - 1));
        }
    };

    const handleContinue = () => {
        if (!activeLesson) return;

        if (answerState === "wrong") {
            setSelectedOption(null);
            setAnswerState("idle");
            return;
        }

        const answeredNumber = questionIndex + 1;
        const isLast = answeredNumber >= lessonQuestions.length;

        if (isLast) {
            setProgress(prev => {
                const alreadyDone = prev.completedIds.includes(activeLesson.id);
                return {
                    completedIds: alreadyDone
                        ? prev.completedIds
                        : [...prev.completedIds, activeLesson.id],
                    xp: prev.xp + activeLesson.xp,
                    streak: prev.streak
                };
            });
            setLessonFinished(true);
            return;
        }

        // After every 5th question (Q5, Q10, Q15), show the country's Office Rules card!
        if (answeredNumber % 5 === 0) {
            setShowRulesBreak(true);
            setSelectedOption(null);
            setAnswerState("idle");
            return;
        }

        setQuestionIndex(prev => prev + 1);
        setSelectedOption(null);
        setAnswerState("idle");
    };

    const handleCloseRulesBreak = () => {
        setShowRulesBreak(false);
        setQuestionIndex(prev => prev + 1);
        setSelectedOption(null);
        setAnswerState("idle");
    };

    const activeIndex = COACHING_LESSONS.findIndex(
        lesson => !progress.completedIds.includes(lesson.id)
    );
    const currentPathLesson =
        activeIndex === -1
            ? COACHING_LESSONS[COACHING_LESSONS.length - 1]
            : COACHING_LESSONS[activeIndex];

    // 1. ToneCoach Hub
    if (view === "hub") {
        return (
            <section className="workspace-page">
                <div className="workspace-eyebrow">
                    Learn with NEMU
                </div>

                <h1 className="workspace-title">
                    Confidence is a skill.
                </h1>

                <p className="workspace-description">
                    Practice better conversations across{" "}
                    {COACHING_LANGUAGES.length} languages and{" "}
                    {COACHING_LESSONS.length} structured lessons.
                </p>

                <div className="workspace-grid">
                    <article className="workspace-panel">
                        <GraduationCap size={32} />
                        <h2>Normal coaching</h2>
                        <p>
                            Choose your region, language, and client language to
                            unlock a tailored language guide, office rules, and{" "}
                            {COACHING_LESSONS.length} lessons (20 questions
                            each).
                        </p>
                        <button
                            type="button"
                            className="workspace-action"
                            onClick={enterNormalCoaching}
                        >
                            {setup
                                ? "Continue normal coaching"
                                : "Start normal coaching"}
                        </button>
                    </article>

                    <article className="workspace-panel">
                        <Brain size={32} />
                        <h2>Personalized coaching</h2>
                        <p>
                            Practice using your own communication patterns and
                            improvement areas.
                        </p>
                        <button
                            type="button"
                            className="workspace-action"
                            disabled
                        >
                            Lesson integration pending
                        </button>
                    </article>

                    <article className="workspace-panel">
                        <Trophy size={28} />
                        <h2>Achievements</h2>
                        <p>
                            {progress.completedIds.length} of{" "}
                            {COACHING_LESSONS.length} lessons completed ·{" "}
                            {progress.xp} XP earned.
                        </p>
                    </article>

                    <article className="workspace-panel">
                        <Target size={28} />
                        <h2>Weekly goals</h2>
                        <p>
                            {progress.streak} day streak.
                            {setup
                                ? ` Approaching clients in ${targetLang.country} (${targetLang.language}).`
                                : " Set your target language to begin."}
                        </p>
                    </article>
                </div>
            </section>
        );
    }

    // 2. Onboarding: Region, Your Language, Client Language
    if (view === "onboarding") {
        return (
            <section className="workspace-page duo-path-shell">
                <div className="duo-path-header">
                    <button
                        type="button"
                        className="duo-back-btn"
                        onClick={() => setView("hub")}
                    >
                        <ArrowLeft size={16} />
                        Back to ToneCoach
                    </button>
                </div>

                <div className="duo-setup-layout">
                    <aside className="duo-mascot-companion">
                        <img
                            src="/nemu-original/nemu.png"
                            alt="NEMU mascot"
                            className="duo-mascot-float"
                        />
                        <div className="duo-speech-bubble is-compact">
                            <p>
                                Tell me where you're from and which client
                                language you're approaching — I'll build your
                                guide and 50 lessons!
                            </p>
                        </div>
                    </aside>

                    <form
                        className="duo-setup-card"
                        onSubmit={handleSaveSetup}
                    >
                        <span className="duo-unit-label">
                            <Globe2 size={14} /> PERSONALIZE NORMAL COACHING
                        </span>
                        <h2>Your Language Setup</h2>
                        <p className="duo-setup-sub">
                            Choose from {COACHING_LANGUAGES.length} global
                            business languages.
                        </p>

                        <label className="duo-field">
                            <span>Your region</span>
                            <select
                                value={draftRegion}
                                onChange={e => setDraftRegion(e.target.value)}
                            >
                                {REGIONS.map(region => (
                                    <option key={region} value={region}>
                                        {region}
                                    </option>
                                ))}
                            </select>
                        </label>

                        <label className="duo-field">
                            <span>Language you speak</span>
                            <select
                                value={draftUserLang}
                                onChange={e => setDraftUserLang(e.target.value)}
                            >
                                {COACHING_LANGUAGES.map(lang => (
                                    <option key={lang.id} value={lang.id}>
                                        {lang.language} ({lang.nativeName}) —{" "}
                                        {lang.country}
                                    </option>
                                ))}
                            </select>
                        </label>

                        <label className="duo-field">
                            <span>Client language you are approaching</span>
                            <select
                                value={draftTargetLang}
                                onChange={e =>
                                    setDraftTargetLang(e.target.value)
                                }
                            >
                                {COACHING_LANGUAGES.map(lang => (
                                    <option key={lang.id} value={lang.id}>
                                        {lang.language} ({lang.nativeName}) —{" "}
                                        {lang.country}
                                    </option>
                                ))}
                            </select>
                        </label>

                        <button type="submit" className="duo-btn is-primary">
                            Build Language Guide & Lessons
                            <ArrowRight size={16} />
                        </button>
                    </form>
                </div>
            </section>
        );
    }

    // 3. Complete Language & Office Etiquette Guide
    if (view === "guide") {
        return (
            <section className="workspace-page duo-path-shell">
                <div className="duo-path-header">
                    <button
                        type="button"
                        className="duo-back-btn"
                        onClick={() => setView("onboarding")}
                    >
                        <ArrowLeft size={16} />
                        Change language
                    </button>

                    <button
                        type="button"
                        className="duo-btn is-primary"
                        onClick={() => setView("path")}
                    >
                        Start 50-Lesson Path
                        <ArrowRight size={16} />
                    </button>
                </div>

                <div className="duo-unit-banner">
                    <div>
                        <span className="duo-unit-label">
                            COMPLETE LANGUAGE & OFFICE GUIDE ·{" "}
                            {targetLang.code}
                        </span>
                        <h2>
                            Approaching {targetLang.country} (
                            {targetLang.language})
                        </h2>
                        <p>
                            From {setup?.userRegion || draftRegion} · Speaking{" "}
                            {userLang.language} → Client speaks{" "}
                            {targetLang.language}
                        </p>
                    </div>
                    <BookOpen size={30} />
                </div>

                <div className="duo-guide-grid">
                    <article className="duo-guide-card">
                        <h3>Communication style</h3>
                        <dl className="duo-dl">
                            <div>
                                <dt>Formality</dt>
                                <dd>{targetLang.formality}</dd>
                            </div>
                            <div>
                                <dt>Directness</dt>
                                <dd>{targetLang.directness}</dd>
                            </div>
                            <div>
                                <dt>Meeting style</dt>
                                <dd>{targetLang.meetingStyle}</dd>
                            </div>
                            <div>
                                <dt>Email opening</dt>
                                <dd>{targetLang.emailOpening}</dd>
                            </div>
                            <div>
                                <dt>Email closing</dt>
                                <dd>{targetLang.emailClosing}</dd>
                            </div>
                        </dl>
                    </article>

                    <article className="duo-guide-card">
                        <h3>
                            <Building2 size={18} /> Common Office Rules in{" "}
                            {targetLang.country}
                        </h3>
                        <ul className="duo-rules-list">
                            {targetLang.officeRules.map((rule, idx) => (
                                <li key={idx}>
                                    <span>{idx + 1}</span>
                                    {rule}
                                </li>
                            ))}
                        </ul>
                    </article>
                </div>

                <article className="duo-guide-card duo-phrases-card">
                    <h3>Key Workplace Phrases</h3>
                    <div className="duo-phrases-grid">
                        {targetLang.keyPhrases.map(phrase => (
                            <div
                                key={phrase.situation}
                                className="duo-phrase-item"
                            >
                                <strong>{phrase.situation}</strong>
                                <p className="is-avoid">
                                    <span>Avoid:</span> {phrase.avoid}
                                </p>
                                <p className="is-prefer">
                                    <span>Prefer:</span> {phrase.prefer}
                                </p>
                                <small>{phrase.note}</small>
                            </div>
                        ))}
                    </div>
                </article>
            </section>
        );
    }

    // 4. Interactive 20-Question Lesson View (with Office Rules card after every 5 Qs + Cultural Q every 6th Q)
    if (view === "lesson" && activeLesson) {
        const progressPct = lessonFinished
            ? 100
            : Math.round(
                  ((questionIndex +
                      (answerState === "correct" || showRulesBreak ? 1 : 0)) /
                      lessonQuestions.length) *
                      100
              );

        const ruleChunkStart =
            Math.floor(questionIndex / 5) * 2 % targetLang.officeRules.length;
        const featuredRules = [
            targetLang.officeRules[ruleChunkStart],
            targetLang.officeRules[
                (ruleChunkStart + 1) % targetLang.officeRules.length
            ],
            targetLang.officeRules[
                (ruleChunkStart + 2) % targetLang.officeRules.length
            ]
        ];

        return (
            <section
                className="workspace-page duo-lesson-shell"
                data-theme={theme}
            >
                <div className="duo-lesson-topbar">
                    <button
                        type="button"
                        className="workspace-icon"
                        aria-label="Exit lesson"
                        onClick={() => setView("path")}
                    >
                        <X size={18} />
                    </button>

                    <div className="duo-progress-track">
                        <div
                            className="duo-progress-fill"
                            style={{ width: `${progressPct}%` }}
                        />
                    </div>

                    <span className="duo-q-counter">
                        {Math.min(questionIndex + 1, lessonQuestions.length)}/
                        {lessonQuestions.length}
                    </span>

                    <div className="duo-stat is-heart">
                        <Heart size={18} fill="currentColor" />
                        <span>{hearts}</span>
                    </div>
                </div>

                {lessonFinished ? (
                    <div className="duo-complete-card">
                        <img
                            src="/nemu-original/nemu.png"
                            alt="NEMU celebrating"
                            className="duo-mascot-hero"
                        />
                        <h2>Lesson {activeLesson.number} complete!</h2>
                        <p>
                            You completed all 20 questions in{" "}
                            <strong>{activeLesson.title}</strong> for{" "}
                            {targetLang.country}.
                        </p>
                        <div className="duo-complete-stats">
                            <div className="duo-stat is-xp">
                                <Zap size={18} />
                                <span>+{activeLesson.xp} XP</span>
                            </div>
                            <div className="duo-stat is-streak">
                                <Flame size={18} />
                                <span>{progress.streak} day streak</span>
                            </div>
                        </div>
                        <button
                            type="button"
                            className="duo-btn is-primary"
                            onClick={() => setView("path")}
                        >
                            Continue 50-lesson path
                        </button>
                    </div>
                ) : showRulesBreak ? (
                    <div className="duo-rules-break">
                        <img
                            src="/nemu-original/nemu.png"
                            alt="NEMU sharing office rules"
                            className="duo-mascot-avatar"
                        />
                        <span className="duo-unit-label">
                            <Building2 size={14} /> OFFICE RULES BREAK ·{" "}
                            {targetLang.country.toUpperCase()}
                        </span>
                        <h2>Quick office rules to remember</h2>
                        <p className="duo-setup-sub">
                            You finished Question {questionIndex + 1}. Next up:
                            a cultural understanding question about people in{" "}
                            {targetLang.country}.
                        </p>
                        <ul className="duo-rules-list">
                            {featuredRules.map((rule, idx) => (
                                <li key={idx}>
                                    <span>{idx + 1}</span>
                                    {rule}
                                </li>
                            ))}
                        </ul>
                        <button
                            type="button"
                            className="duo-btn is-primary"
                            onClick={handleCloseRulesBreak}
                        >
                            Continue to Question {questionIndex + 2}
                            <ArrowRight size={16} />
                        </button>
                    </div>
                ) : currentQuestion ? (
                    <>
                        <div className="duo-lesson-body">
                            {currentQuestion.isCulturalUnderstanding && (
                                <div className="duo-culture-badge">
                                    <Users size={14} />
                                    Cultural Understanding · People of{" "}
                                    {targetLang.country}
                                </div>
                            )}

                            <div className="duo-mascot-row">
                                <img
                                    src="/nemu-original/nemu.png"
                                    alt="NEMU mascot"
                                    className="duo-mascot-avatar"
                                />
                                <div className="duo-speech-bubble">
                                    <span className="duo-speech-context">
                                        {currentQuestion.context}
                                    </span>
                                    <p>{currentQuestion.prompt}</p>
                                </div>
                            </div>

                            <div className="duo-options-grid">
                                {currentQuestion.options.map((option, idx) => {
                                    const isSelected = selectedOption === idx;
                                    const isCorrectChoice =
                                        answerState !== "idle" &&
                                        idx === currentQuestion.correctIndex;
                                    const isWrongChoice =
                                        answerState === "wrong" && isSelected;

                                    return (
                                        <button
                                            key={idx}
                                            type="button"
                                            disabled={answerState === "correct"}
                                            onClick={() => {
                                                if (answerState === "idle") {
                                                    setSelectedOption(idx);
                                                }
                                            }}
                                            className={`duo-option ${
                                                isSelected ? "is-selected" : ""
                                            } ${
                                                isCorrectChoice
                                                    ? "is-correct"
                                                    : ""
                                            } ${
                                                isWrongChoice ? "is-wrong" : ""
                                            }`}
                                        >
                                            <span className="duo-option-key">
                                                {idx + 1}
                                            </span>
                                            <span>{option}</span>
                                        </button>
                                    );
                                })}
                            </div>
                        </div>

                        <div
                            className={`duo-feedback-bar ${
                                answerState === "correct"
                                    ? "is-correct"
                                    : answerState === "wrong"
                                    ? "is-wrong"
                                    : ""
                            }`}
                        >
                            <div className="duo-feedback-inner">
                                {answerState === "correct" && (
                                    <div className="duo-feedback-copy">
                                        <strong>
                                            <Sparkles size={16} /> Nice work!
                                        </strong>
                                        <span>
                                            {currentQuestion.explanation}
                                        </span>
                                    </div>
                                )}
                                {answerState === "wrong" && (
                                    <div className="duo-feedback-copy">
                                        <strong>Not quite — try again!</strong>
                                        <span>
                                            {currentQuestion.explanation}
                                        </span>
                                    </div>
                                )}
                                {answerState === "idle" && (
                                    <div className="duo-feedback-copy">
                                        <span>
                                            {currentQuestion.isCulturalUnderstanding
                                                ? "Every 6th question builds cultural understanding."
                                                : "Office rules appear after every 5 questions."}
                                        </span>
                                    </div>
                                )}

                                {answerState === "idle" ? (
                                    <button
                                        type="button"
                                        className="duo-btn is-primary"
                                        disabled={selectedOption === null}
                                        onClick={handleCheck}
                                    >
                                        Check
                                    </button>
                                ) : (
                                    <button
                                        type="button"
                                        className={`duo-btn ${
                                            answerState === "correct"
                                                ? "is-primary"
                                                : "is-retry"
                                        }`}
                                        onClick={handleContinue}
                                    >
                                        {answerState === "correct"
                                            ? "Continue"
                                            : "Try again"}
                                    </button>
                                )}
                            </div>
                        </div>
                    </>
                ) : null}
            </section>
        );
    }

    // 5. 50-Lesson Duolingo-style Path View
    return (
        <section className="workspace-page duo-path-shell">
            <div className="duo-path-header">
                <button
                    type="button"
                    className="duo-back-btn"
                    onClick={() => setView("hub")}
                >
                    <ArrowLeft size={16} />
                    Back to ToneCoach
                </button>

                <div className="duo-path-actions">
                    <button
                        type="button"
                        className="duo-back-btn"
                        onClick={() => setView("guide")}
                    >
                        <BookOpen size={15} />
                        Language Guide
                    </button>
                    <button
                        type="button"
                        className="duo-back-btn"
                        onClick={() => setView("onboarding")}
                    >
                        <Globe2 size={15} />
                        {targetLang.code}
                    </button>
                </div>

                <div className="duo-stats-bar">
                    <div className="duo-stat is-streak">
                        <Flame size={17} />
                        <span>{progress.streak}</span>
                    </div>
                    <div className="duo-stat is-xp">
                        <Zap size={17} />
                        <span>{progress.xp} XP</span>
                    </div>
                    <div className="duo-stat is-heart">
                        <Heart size={17} fill="currentColor" />
                        <span>{hearts}</span>
                    </div>
                </div>
            </div>

            <div className="duo-unit-banner">
                <div>
                    <span className="duo-unit-label">
                        {userLang.language.toUpperCase()} →{" "}
                        {targetLang.language.toUpperCase()} ({targetLang.country}
                        )
                    </span>
                    <h2>
                        {COACHING_LESSONS.length} Lessons · 20 Questions Each
                    </h2>
                    <p>
                        {progress.completedIds.length} of{" "}
                        {COACHING_LESSONS.length} lessons completed · Office
                        rules every 5 Qs · People culture every 6th Q
                    </p>
                </div>
                <MessageSquare size={28} />
            </div>

            <div className="duo-path-stage">
                <aside className="duo-mascot-companion">
                    <img
                        src="/nemu-original/nemu.png"
                        alt="NEMU coaching mascot"
                        className="duo-mascot-float"
                    />
                    <div className="duo-speech-bubble is-compact">
                        <p>{currentPathLesson.mascotTip}</p>
                    </div>
                </aside>

                <div className="duo-units-stack">
                    {UNIT_GROUPS.map(group => (
                        <div key={group.unit} className="duo-unit-section">
                            <div className="duo-unit-divider">
                                <span>{group.title}</span>
                            </div>

                            <div className="duo-nodes-column">
                                {group.lessons.map(lesson => {
                                    const globalIdx = lesson.number - 1;
                                    const completed =
                                        progress.completedIds.includes(
                                            lesson.id
                                        );
                                    const unlocked =
                                        globalIdx === 0 ||
                                        progress.completedIds.includes(
                                            COACHING_LESSONS[globalIdx - 1].id
                                        );
                                    const isCurrent =
                                        unlocked &&
                                        !completed &&
                                        globalIdx === activeIndex;

                                    return (
                                        <div
                                            key={lesson.id}
                                            className={`duo-node-row is-${lesson.offset}`}
                                        >
                                            <button
                                                type="button"
                                                disabled={!unlocked}
                                                onClick={() =>
                                                    openLesson(lesson)
                                                }
                                                className={`duo-node ${
                                                    completed
                                                        ? "is-completed"
                                                        : isCurrent
                                                        ? "is-current"
                                                        : unlocked
                                                        ? "is-unlocked"
                                                        : "is-locked"
                                                }`}
                                                aria-label={`Lesson ${lesson.number}: ${lesson.title}`}
                                            >
                                                {completed ? (
                                                    <Check
                                                        size={28}
                                                        strokeWidth={3}
                                                    />
                                                ) : unlocked ? (
                                                    <Star
                                                        size={26}
                                                        fill="currentColor"
                                                    />
                                                ) : (
                                                    <Lock size={22} />
                                                )}
                                            </button>
                                            <div className="duo-node-meta">
                                                <strong>
                                                    {lesson.number}.{" "}
                                                    {lesson.title}
                                                </strong>
                                                <small>
                                                    {lesson.subtitle} · 20 Qs ·{" "}
                                                    {lesson.xp} XP
                                                </small>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}
