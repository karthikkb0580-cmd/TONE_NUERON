export type CulturalQuestion = {
    prompt: string;
    options: [string, string, string];
    correctIndex: 0 | 1 | 2;
    explanation: string;
};

export type KeyPhrase = {
    situation: string;
    avoid: string;
    prefer: string;
    note: string;
};

export type CoachingLanguage = {
    id: string;
    code: string;
    language: string;
    nativeName: string;
    region: string;
    country: string;
    formality: string;
    directness: string;
    meetingStyle: string;
    emailOpening: string;
    emailClosing: string;
    officeRules: string[];
    keyPhrases: KeyPhrase[];
    culturalUnderstanding: CulturalQuestion[];
};

export const COACHING_LANGUAGES: CoachingLanguage[] = [
    {
        id: "en-us",
        code: "US",
        language: "English (US)",
        nativeName: "English",
        region: "North America",
        country: "United States",
        formality: "Friendly, low-hierarchy, first-name basis quickly",
        directness: "Direct and optimistic — lead with the bottom line",
        meetingStyle: "Time-boxed, action-oriented, open brainstorming",
        emailOpening: "Hi [Name], Hope your week is going well.",
        emailClosing: "Best, [Your Name]",
        officeRules: [
            "Start and end meetings on time; send a short agenda beforehand.",
            "Keep emails concise and front-load the ask in the first two lines.",
            "Give positive context before constructive feedback.",
            "Respect focus blocks on shared calendars before dropping in.",
            "Confirm ownership and deadlines in writing after every call.",
            "Avoid calling outside normal business hours unless urgent."
        ],
        keyPhrases: [
            {
                situation: "Asking for an update",
                avoid: "Send the report now.",
                prefer: "Could you share the report by 3 PM so we can keep launch on track?",
                note: "Direct asks land well when paired with a clear reason."
            },
            {
                situation: "Disagreeing politely",
                avoid: "That won't work.",
                prefer: "I like that direction — one risk I'd watch is the timeline.",
                note: "Appreciation softens disagreement without slowing decisions."
            },
            {
                situation: "Following up",
                avoid: "Why haven't you replied?",
                prefer: "Bumping this up in case it got buried — happy to help unblock it.",
                note: "Assumes good intent while keeping momentum."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "In the United States, why do colleagues often say 'Great idea, let's circle back'?",
                options: [
                    "They may want to move the meeting forward while reviewing it later.",
                    "They are ending the professional relationship immediately.",
                    "They expect you to send a handwritten letter."
                ],
                correctIndex: 0,
                explanation: "It keeps the meeting positive and on schedule; follow up with a short written note to clarify next steps."
            },
            {
                prompt: "What do US teammates generally value most in early project updates?",
                options: [
                    "Ten minutes of background history before the point.",
                    "A clear headline summary followed by risks and next steps.",
                    "Waiting until everything is 100% finished before sharing."
                ],
                correctIndex: 1,
                explanation: "Leading with the bottom line respects busy schedules and speeds up decisions."
            },
            {
                prompt: "How is hierarchy typically handled in many US offices?",
                options: [
                    "Junior staff rarely speak unless asked directly by executives.",
                    "Most teams encourage respectful, open input across levels.",
                    "First names are forbidden in emails."
                ],
                correctIndex: 1,
                explanation: "US workplaces tend to be collaborative and expect constructive ideas from everyone."
            }
        ]
    },
    {
        id: "en-gb",
        code: "GB",
        language: "English (UK)",
        nativeName: "English",
        region: "Europe",
        country: "United Kingdom",
        formality: "Polite, understated, warm without over-sharing",
        directness: "Indirect — softening phrases carry real meaning",
        meetingStyle: "Orderly, diplomatic, values understatement",
        emailOpening: "Hello [Name], I hope you're having a good week.",
        emailClosing: "Kind regards, [Your Name]",
        officeRules: [
            "Read diplomatic phrasing carefully ('quite good' may mean average).",
            "Arrive a few minutes early; punctuality shows respect.",
            "Avoid overly loud self-promotion; let results speak calmly.",
            "Use 'please' and 'thank you' naturally in written requests.",
            "Respect 'out of office' replies and avoid chasing on holidays.",
            "Summarize agreed actions clearly in a polite wrap-up email."
        ],
        keyPhrases: [
            {
                situation: "Giving critique",
                avoid: "This draft has major flaws.",
                prefer: "I wonder if we might tighten the second section for clarity.",
                note: "Understated phrasing feels respectful rather than blunt."
            },
            {
                situation: "Declining a request",
                avoid: "I can't do that.",
                prefer: "I'm afraid my schedule is quite full this week — could we look at Monday?",
                note: "Gentle framing paired with a clear alternative works best."
            },
            {
                situation: "Prompting a decision",
                avoid: "Decide today.",
                prefer: "Would you be able to confirm by Thursday so we stay on schedule?",
                note: "Polite modals keep urgency clear."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "If a UK colleague says 'With respect, I have a slight concern', what do they usually mean?",
                options: [
                    "They completely agree and have no doubts.",
                    "They strongly disagree or see a serious issue.",
                    "They didn't read the message."
                ],
                correctIndex: 1,
                explanation: "British business communication often uses soft language to signal strong concerns diplomatically."
            },
            {
                prompt: "Why might UK professionals pause before giving blunt praise or criticism?",
                options: [
                    "Understatement and modesty are widely valued socially.",
                    "They dislike the project completely.",
                    "They prefer only numerical codes."
                ],
                correctIndex: 0,
                explanation: "Measured tone is seen as thoughtful, balanced, and trustworthy."
            },
            {
                prompt: "What helps build rapport quickly with UK clients?",
                options: [
                    "Jumping straight to demands with zero greeting.",
                    "Brief polite small talk followed by structured, calm clarity.",
                    "Repeating the ask in all caps."
                ],
                correctIndex: 1,
                explanation: "A touch of courtesy sets a cooperative tone for the entire meeting."
            }
        ]
    },
    {
        id: "hi-in",
        code: "IN",
        language: "Hindi",
        nativeName: "हिन्दी",
        region: "South Asia",
        country: "India",
        formality: "Respectful — use titles or 'ji' with senior stakeholders",
        directness: "Relational and polite; directness rises with trust",
        meetingStyle: "Warm openings, collaborative discussion, respect for elders",
        emailOpening: "Namaste / Hello [Name] ji, I hope you are doing well.",
        emailClosing: "Warm regards, [Your Name]",
        officeRules: [
            "Open conversations with a warm greeting before jumping to work.",
            "Show visible respect to senior decision-makers during calls.",
            "Confirm timelines gently in writing to avoid ambiguous 'soon'.",
            "Be flexible with dynamic scheduling while protecting key milestones.",
            "Use clear, simple phrasing when working across multilingual teams.",
            "Acknowledge collective team effort, not only individual credit."
        ],
        keyPhrases: [
            {
                situation: "Checking deadline",
                avoid: "Why is it late?",
                prefer: "Just checking in on the timeline — is there anything I can help unblock?",
                note: "Helpful tone avoids embarrassment and gets honest updates."
            },
            {
                situation: "Saying no",
                avoid: "Impossible.",
                prefer: "This will be tight by tomorrow; we can deliver a solid version by Thursday.",
                note: "A constructive alternative protects relationships."
            },
            {
                situation: "Greeting seniors",
                avoid: "Hey, quick thing.",
                prefer: "Good morning [Name], whenever you have two minutes, I'd appreciate your input.",
                note: "Respectful framing builds instant goodwill."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "In India, why might a colleague say 'I will try my best' instead of a flat 'No'?",
                options: [
                    "They are deliberately hiding information.",
                    "Politeness and preserving harmony often make direct refusal uncomfortable.",
                    "They forgot the deadline."
                ],
                correctIndex: 1,
                explanation: "Check in gently on specific milestones and offer support so everyone aligns on a realistic date."
            },
            {
                prompt: "Why do meetings in India often begin with a few minutes of personal check-in?",
                options: [
                    "Trust and human warmth strengthen working relationships.",
                    "People forgot the agenda.",
                    "Work topics are not allowed in the first hour."
                ],
                correctIndex: 0,
                explanation: "Building personal rapport first makes collaboration smoother and faster afterward."
            },
            {
                prompt: "What earns lasting respect when leading Indian clients?",
                options: [
                    "Interrupting loudly to dominate the call.",
                    "Patience, clear written summaries, and respectful warmth.",
                    "Skipping greetings completely."
                ],
                correctIndex: 1,
                explanation: "Combining warmth with crisp clarity respects both relationships and delivery."
            }
        ]
    },
    {
        id: "kn-in",
        code: "IN",
        language: "Kannada",
        nativeName: "ಕನ್ನಡ",
        region: "South Asia",
        country: "India (Karnataka)",
        formality: "Courteous and respectful — polite 'neevu' tone with clients",
        directness: "Balanced politeness with practical, collaborative clarity",
        meetingStyle: "Thoughtful, respectful, tech-friendly, calm pacing",
        emailOpening: "Namaskara [Name], I hope your week is going well.",
        emailClosing: "Warm regards, [Your Name]",
        officeRules: [
            "Start calls warmly with a courteous greeting like 'Namaskara'.",
            "Speak calmly and give others space to finish their thoughts.",
            "Pair verbal agreement with a brief written recap of next steps.",
            "Respect local festival holidays when planning project launches.",
            "Keep technical explanations concise and structured.",
            "Show appreciation for team collaboration publicly."
        ],
        keyPhrases: [
            {
                situation: "Opening a call",
                avoid: "Let's start, I'm busy.",
                prefer: "Namaskara [Name], thank you for making time today.",
                note: "A warm opening immediately sets a respectful tone."
            },
            {
                situation: "Requesting changes",
                avoid: "Change this immediately.",
                prefer: "Could we adjust this section slightly so it matches the brief?",
                note: "Collaborative wording encourages ownership."
            },
            {
                situation: "Following up",
                avoid: "Still waiting.",
                prefer: "Sharing a gentle follow-up whenever you have a moment to review.",
                note: "Calm reminders maintain strong rapport."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What signals respect when addressing a senior Kannada-speaking stakeholder?",
                options: [
                    "Using casual slang from the very first message.",
                    "A polite opening, respectful tone, and attentive listening.",
                    "Talking over them to save time."
                ],
                correctIndex: 1,
                explanation: "Polite respect and patience are deeply valued in Karnataka's business culture."
            },
            {
                prompt: "How do teams in Bengaluru often balance speed and courtesy?",
                options: [
                    "Warm greetings followed by crisp, practical problem-solving.",
                    "Avoiding agendas and deadlines entirely.",
                    "Sending only voice notes without summaries."
                ],
                correctIndex: 0,
                explanation: "Modern tech teams appreciate kindness paired with clear ownership."
            },
            {
                prompt: "Why is confirming action items politely after a meeting helpful?",
                options: [
                    "It proves you don't trust teammates.",
                    "It keeps multilingual stakeholders aligned on exact expectations.",
                    "It is only required for legal contracts."
                ],
                correctIndex: 1,
                explanation: "Clear written summaries eliminate ambiguity without sounding demanding."
            }
        ]
    },
    {
        id: "ta-in",
        code: "IN",
        language: "Tamil",
        nativeName: "தமிழ்",
        region: "South Asia",
        country: "India (Tamil Nadu)",
        formality: "Dignified and respectful — honor seniority and preparation",
        directness: "Courteous, thoughtful, appreciates well-reasoned logic",
        meetingStyle: "Prepared, respectful, values substance over hype",
        emailOpening: "Vanakkam [Name], I hope you are doing well.",
        emailClosing: "With warm regards, [Your Name]",
        officeRules: [
            "Come well prepared with clear facts and figures.",
            "Greet respectfully ('Vanakkam' or 'Good morning') before business.",
            "Give senior leaders uninterrupted space to share perspectives.",
            "Keep commitments realistic and communicate delays early.",
            "Acknowledge hard work and craftsmanship genuinely.",
            "Avoid overly flashy claims; prefer grounded proof."
        ],
        keyPhrases: [
            {
                situation: "Presenting a proposal",
                avoid: "Just trust me, it's awesome.",
                prefer: "Here is the data behind our recommendation and the rollout plan.",
                note: "Substance and preparation build strong credibility."
            },
            {
                situation: "Asking for feedback",
                avoid: "Any problems?",
                prefer: "We would greatly value your thoughts on this approach.",
                note: "Respectful invitation encourages honest feedback."
            },
            {
                situation: "Clarifying dates",
                avoid: "Finish it soon.",
                prefer: "Would Friday evening be comfortable for sharing the final draft?",
                note: "Checks feasibility respectfully."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What tends to build trust fastest with Tamil-speaking clients?",
                options: [
                    "Modesty backed by thorough preparation and clear logic.",
                    "Exaggerated promises without details.",
                    "Casual jokes replacing the agenda."
                ],
                correctIndex: 0,
                explanation: "Humility paired with deep competence leaves a lasting impression."
            },
            {
                prompt: "Why might a respectful silence follow a question in a meeting?",
                options: [
                    "People are thinking carefully before giving a considered answer.",
                    "Nobody understood the language.",
                    "They want to hang up."
                ],
                correctIndex: 0,
                explanation: "Allowing a moment of reflection often yields much stronger input."
            },
            {
                prompt: "How should you share constructive feedback?",
                options: [
                    "Publicly and bluntly.",
                    "Privately, calmly, and with practical suggestions.",
                    "Through sarcastic remarks."
                ],
                correctIndex: 1,
                explanation: "Preserving dignity keeps motivation and trust high."
            }
        ]
    },
    {
        id: "es-es",
        code: "ES",
        language: "Spanish",
        nativeName: "Español",
        region: "Europe / Latin America",
        country: "Spain & Latin America",
        formality: "Start with 'usted' / polite tone until invited to use 'tú'",
        directness: "Warm, expressive, relationship-first",
        meetingStyle: "Lively, personal, values human connection",
        emailOpening: "Hola [Name], espero que estés muy bien.",
        emailClosing: "Un saludo cordial, [Your Name]",
        officeRules: [
            "Begin conversations with genuine warmth and personal greeting.",
            "Respect longer midday meal windows in Spain and some LATAM cities.",
            "Build trust through personal rapport before pushing hard closes.",
            "Mirror the client's formality level in greetings and sign-offs.",
            "Allow lively overlapping discussion without assuming hostility.",
            "Summarize agreements warmly in writing afterward."
        ],
        keyPhrases: [
            {
                situation: "Opening an email",
                avoid: "Send the invoice.",
                prefer: "Hola [Name], espero que tengas una gran semana. Te adjunto la factura.",
                note: "Warmth makes direct requests feel collaborative."
            },
            {
                situation: "Following up",
                avoid: "No reply yet?",
                prefer: "Solo quería dar seguimiento con calma — dime si necesitas algún dato adicional.",
                note: "Helpful energy prevents defensiveness."
            },
            {
                situation: "Scheduling",
                avoid: "Meet me at 1 PM.",
                prefer: "¿Te viene bien reunirnos mañana a las 4 PM o prefieres otra hora?",
                note: "Respects meal times and flexible preferences."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "Why do Spanish-speaking clients often spend time chatting before discussing contracts?",
                options: [
                    "They trust people first and business proposals second.",
                    "They are avoiding the work.",
                    "Contracts are forbidden in meetings."
                ],
                correctIndex: 0,
                explanation: "Personal connection is the foundation of long-term partnership."
            },
            {
                prompt: "What does expressive hand gestures and animated tone usually signal?",
                options: [
                    "Disrespect and anger.",
                    "Genuine engagement, warmth, and enthusiasm.",
                    "Total boredom."
                ],
                correctIndex: 1,
                explanation: "Expressiveness is a natural sign of energy and interest."
            },
            {
                prompt: "How should you address a brand-new senior contact in Spanish?",
                options: [
                    "Immediately with casual slang.",
                    "With polite formality until they invite a more casual tone.",
                    "Without any greeting."
                ],
                correctIndex: 1,
                explanation: "Starting politely shows respect across Spain and Latin America."
            }
        ]
    },
    {
        id: "fr-fr",
        code: "FR",
        language: "French",
        nativeName: "Français",
        region: "Europe",
        country: "France",
        formality: "Always start with 'vous' and 'Bonjour' — polish matters",
        directness: "Articulate, thoughtful debate is valued",
        meetingStyle: "Analytical, conceptual, enjoys well-reasoned discussion",
        emailOpening: "Bonjour [Name], j'espère que vous allez bien.",
        emailClosing: "Bien cordialement, [Your Name]",
        officeRules: [
            "Always greet with 'Bonjour' before asking any question.",
            "Use 'vous' with new clients until they suggest switching to 'tu'.",
            "Expect healthy debate — questioning ideas shows engagement.",
            "Protect lunch breaks and evening disconnect rights (droit à la déconnexion).",
            "Write structured, grammatically careful emails.",
            "Present the rationale clearly before jumping to conclusions."
        ],
        keyPhrases: [
            {
                situation: "Starting a message",
                avoid: "Quick question: where is the file?",
                prefer: "Bonjour [Name], auriez-vous un instant pour me partager le fichier ?",
                note: "Skipping 'Bonjour' can feel abrupt in France."
            },
            {
                situation: "Debating a point",
                avoid: "You're wrong.",
                prefer: "Je comprends votre point, mais je propose qu'on regarde aussi l'impact budget.",
                note: "Structured counterpoints are welcomed."
            },
            {
                situation: "Closing politely",
                avoid: "Thx.",
                prefer: "Je vous remercie par avance. Bien cordialement.",
                note: "Thoughtful closings reinforce professionalism."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "In France, if a colleague challenges your proposal during a meeting, what usually drives it?",
                options: [
                    "Personal hostility toward you.",
                    "Intellectual engagement and desire to test the logic.",
                    "Refusal to work on the team."
                ],
                correctIndex: 1,
                explanation: "Constructive debate is viewed as a sign of respect and rigor."
            },
            {
                prompt: "Why is avoiding work emails late at night especially respected in France?",
                options: [
                    "Work-life boundaries are strongly protected both culturally and legally.",
                    "Computers turn off at 5 PM.",
                    "Email is banned on Fridays."
                ],
                correctIndex: 0,
                explanation: "Respecting off-hours builds long-term goodwill with French teams."
            },
            {
                prompt: "Why should you always say 'Bonjour' before a quick request?",
                options: [
                    "It acknowledges the other person as a human before the transaction.",
                    "It is only required in restaurants.",
                    "It changes the time zone."
                ],
                correctIndex: 0,
                explanation: "A polite greeting is considered essential courtesy in French culture."
            }
        ]
    },
    {
        id: "de-de",
        code: "DE",
        language: "German",
        nativeName: "Deutsch",
        region: "Europe",
        country: "Germany",
        formality: "Start with 'Sie' and last name until invited to use 'du'",
        directness: "Clear, factual, transparent, low fluff",
        meetingStyle: "Punctual, agenda-driven, thorough documentation",
        emailOpening: "Guten Tag [Name],",
        emailClosing: "Mit freundlichen Grüßen, [Your Name]",
        officeRules: [
            "Be strictly punctual — even 5 minutes late should be messaged ahead.",
            "Come with clear data, structure, and realistic timelines.",
            "Separate critique of the work from criticism of the person.",
            "Stick to the agenda and respect ending times.",
            "Keep written agreements thorough and precise.",
            "Avoid excessive superlatives; stick to verifiable facts."
        ],
        keyPhrases: [
            {
                situation: "Giving feedback",
                avoid: "Awesome job!! Tiny tiny thing though...",
                prefer: "The structure is solid; section 3 needs updated Q4 figures.",
                note: "Direct clarity is respected and rarely taken personally."
            },
            {
                situation: "Starting a call",
                avoid: "So how's the weather? Wild weekend?",
                prefer: "Guten Tag [Name], thank you for joining. Today we have three agenda points.",
                note: "Focused openings show respect for time."
            },
            {
                situation: "Committing to dates",
                avoid: "We'll try soon!",
                prefer: "We will deliver the revised draft on Tuesday at 14:00 CET.",
                note: "Reliability matters more than optimistic guesses."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "When a German colleague gives blunt, unpadded feedback, how should you read it?",
                options: [
                    "They dislike you personally.",
                    "They are offering honest, respectful clarity to improve the work.",
                    "They want to cancel the project."
                ],
                correctIndex: 1,
                explanation: "In Germany, honesty is considered more respectful than sugar-coating."
            },
            {
                prompt: "What builds the strongest trust with German clients?",
                options: [
                    "Consistent punctuality, preparation, and keeping promises.",
                    "Improvising on the spot with bold claims.",
                    "Skipping documentation."
                ],
                correctIndex: 0,
                explanation: "Reliability and thoroughness are core professional values."
            },
            {
                prompt: "When should you switch from 'Sie' to 'du'?",
                options: [
                    "In the very first email.",
                    "Only when they offer or clearly invite the informal form.",
                    "Never, even with family."
                ],
                correctIndex: 1,
                explanation: "Letting the senior party initiate keeps interactions respectful."
            }
        ]
    },
    {
        id: "ja-jp",
        code: "JP",
        language: "Japanese",
        nativeName: "日本語",
        region: "East Asia",
        country: "Japan",
        formality: "High — use '-san', polite language, and thoughtful humility",
        directness: "Indirect and harmonious; read context carefully",
        meetingStyle: "Consensus-oriented, quiet reflection, pre-alignment helps",
        emailOpening: "いつもお世話になっております。[Name]様",
        emailClosing: "よろしくお願いいたします。",
        officeRules: [
            "Arrive 5 minutes early; punctuality is a baseline sign of respect.",
            "Share proposals before meetings so teams can review and align.",
            "Avoid putting someone on the spot to say 'no' publicly.",
            "Keep voice volume calm and allow pauses for reflection.",
            "Acknowledge receipts and emails promptly and courteously.",
            "Follow up with polite, clear summaries honoring group consensus."
        ],
        keyPhrases: [
            {
                situation: "Handling a difficult ask",
                avoid: "No, impossible.",
                prefer: "That may be a bit challenging with our current schedule — could we explore next week?",
                note: "Soft refusal protects harmony while staying honest."
            },
            {
                situation: "Addressing clients",
                avoid: "Hey Tanaka!",
                prefer: "Tanaka-san, thank you for your continued support.",
                note: "Using '-san' maintains courteous respect."
            },
            {
                situation: "Seeking alignment",
                avoid: "Approve this right now.",
                prefer: "Whenever convenient, I would appreciate your review before Friday.",
                note: "Respects internal consensus processes."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "In Japan, why might a colleague pause quietly before responding?",
                options: [
                    "They are bored and ignoring you.",
                    "They are thoughtfully weighing the words and impact on harmony.",
                    "The call has frozen."
                ],
                correctIndex: 1,
                explanation: "Silence is considered respectful reflection rather than awkwardness."
            },
            {
                prompt: "If a Japanese client says 'We will consider it carefully', what might it indicate?",
                options: [
                    "Guaranteed immediate approval.",
                    "They may have hesitations or need internal consensus first.",
                    "They didn't hear you."
                ],
                correctIndex: 1,
                explanation: "Give space and offer helpful clarification without pressuring."
            },
            {
                prompt: "Why is sharing materials ahead of a meeting especially valued?",
                options: [
                    "It supports consensus-building (nemawashi) so everyone feels prepared.",
                    "It replaces the need for ever speaking.",
                    "Slides are illegal during meetings."
                ],
                correctIndex: 0,
                explanation: "Pre-alignment helps meetings run smoothly and harmoniously."
            }
        ]
    },
    {
        id: "zh-cn",
        code: "CN",
        language: "Mandarin Chinese",
        nativeName: "中文",
        region: "East Asia",
        country: "China",
        formality: "Respectful — honor titles and senior leadership",
        directness: "Preserves 'face' (mianzi); avoid public confrontation",
        meetingStyle: "Hierarchical, relational, values swift execution once aligned",
        emailOpening: "您好 [Name] / Hello [Name],",
        emailClosing: "顺祝商祺 / Best regards,",
        officeRules: [
            "Protect colleagues' dignity ('face') — give critical feedback privately.",
            "Show visible respect to the most senior person in the room.",
            "Build steady trust (guanxi) through consistency and helpfulness.",
            "Be responsive on preferred business chat apps when active.",
            "Prepare clear, visual summaries for executive review.",
            "Confirm expectations patiently to ensure mutual clarity."
        ],
        keyPhrases: [
            {
                situation: "Flagging a mistake",
                avoid: "Your numbers are wrong.",
                prefer: "Could we double-check this figure together privately before sharing?",
                note: "Protects face and encourages fast correction."
            },
            {
                situation: "Opening rapport",
                avoid: "Let's sign now.",
                prefer: "Thank you for your time — we value building a strong long-term partnership.",
                note: "Long-term commitment resonates deeply."
            },
            {
                situation: "Confirming delivery",
                avoid: "Hurry up.",
                prefer: "Just checking how things are progressing so we can coordinate the next step.",
                note: "Cooperative phrasing keeps trust intact."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What does protecting 'face' (mianzi) mean in Chinese workplaces?",
                options: [
                    "Never showing your camera.",
                    "Preserving everyone's dignity and avoiding public embarrassment.",
                    "Only complimenting yourself."
                ],
                correctIndex: 1,
                explanation: "Handling tough feedback privately keeps relationships strong and productive."
            },
            {
                prompt: "Why do senior leaders often enter first or speak first in meetings?",
                options: [
                    "Respect for hierarchy and experience guides group alignment.",
                    "They forgot the seating chart.",
                    "Juniors are not allowed to take notes."
                ],
                correctIndex: 0,
                explanation: "Acknowledging hierarchy smoothly earns immediate respect."
            },
            {
                prompt: "What strengthens long-term partnerships with Chinese teams?",
                options: [
                    "Short-term pressure tactics.",
                    "Patience, reliability, and genuine relationship investment.",
                    "Ignoring follow-up notes."
                ],
                correctIndex: 1,
                explanation: "Trust grows steadily through consistent, respectful follow-through."
            }
        ]
    },
    {
        id: "ko-kr",
        code: "KR",
        language: "Korean",
        nativeName: "한국어",
        region: "East Asia",
        country: "South Korea",
        formality: "Polite honorifics and titles; high respect for seniority",
        directness: "Harmonious, observant of context (nunchi)",
        meetingStyle: "Fast-paced execution once leadership aligns",
        emailOpening: "안녕하세요 [Name]님,",
        emailClosing: "감사합니다. [Your Name] 드림",
        officeRules: [
            "Use polite honorifics and job titles ('-nim' or title).",
            "Respond promptly — quick communication signals dedication.",
            "Be mindful of group harmony and unspoken cues ('nunchi').",
            "Deliver crisp summaries to senior leaders before deep details.",
            "Avoid interrupting senior speakers during meetings.",
            "Follow through quickly on agreed action items."
        ],
        keyPhrases: [
            {
                situation: "Addressing contacts",
                avoid: "Hey Kim!",
                prefer: "Kim-nim, thank you for reviewing our proposal.",
                note: "Respectful honorifics show strong professionalism."
            },
            {
                situation: "Sharing concerns",
                avoid: "This plan is bad.",
                prefer: "May I share one small concern privately after the meeting?",
                note: "Protects harmony in front of leadership."
            },
            {
                situation: "Closing emails",
                avoid: "Done.",
                prefer: "Thank you for your time — please let me know if anything needs adjustment.",
                note: "Courteous closings reinforce trust."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What is 'nunchi' in Korean workplace communication?",
                options: [
                    "A lunch voucher app.",
                    "The ability to sense mood, hierarchy, and unspoken cues.",
                    "A type of spreadsheet."
                ],
                correctIndex: 1,
                explanation: "Good 'nunchi' helps you read the room and respond with tact."
            },
            {
                prompt: "Why is prompt acknowledgment valued by Korean teams?",
                options: [
                    "It shows reliability and active commitment ('ppalli-ppalli' energy).",
                    "Emails expire after 10 minutes.",
                    "They dislike written replies."
                ],
                correctIndex: 0,
                explanation: "Even a quick 'received, will share by 4 PM' builds huge confidence."
            },
            {
                prompt: "How should disagreement with a senior stakeholder be raised?",
                options: [
                    "Bluntly in front of everyone.",
                    "Respectfully, framed as helpful context or discussed privately.",
                    "By ignoring the decision."
                ],
                correctIndex: 1,
                explanation: "Tact preserves respect while still surfacing important risks."
            }
        ]
    },
    {
        id: "pt-br",
        code: "BR",
        language: "Portuguese",
        nativeName: "Português",
        region: "South America",
        country: "Brazil",
        formality: "Warm, approachable, relationship-driven",
        directness: "Soft and diplomatic; tone matters deeply",
        meetingStyle: "Friendly, creative, conversational",
        emailOpening: "Olá [Name], tudo bem?",
        emailClosing: "Um abraço / Atenciosamente, [Your Name]",
        officeRules: [
            "Open every call or message with a friendly check-in.",
            "Keep criticism warm and collaborative rather than blunt.",
            "Allow a few minutes of conversation to build comfort.",
            "Confirm final decisions clearly in writing with kindness.",
            "Celebrate team wins warmly and generously.",
            "Show genuine curiosity about people, not just tasks."
        ],
        keyPhrases: [
            {
                situation: "Opening a message",
                avoid: "Need this file ASAP.",
                prefer: "Olá [Name], tudo bem? Você consegue me enviar o arquivo hoje?",
                note: "Warmth keeps fast asks pleasant."
            },
            {
                situation: "Giving feedback",
                avoid: "This doesn't work.",
                prefer: "Adorei a base! Vamos ajustar esse trecho juntos para ficar ainda melhor.",
                note: "Positive framing motivates collaboration."
            },
            {
                situation: "Rescheduling",
                avoid: "Moving the call.",
                prefer: "Podemos ajustar nosso horário para quinta? Quero dar total atenção ao tema.",
                note: "Shows care and respect."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "Why do Brazilian colleagues often check 'Tudo bem?' before business?",
                options: [
                    "Human warmth and friendship fuel strong teamwork.",
                    "It is a secret password.",
                    "They forgot why they called."
                ],
                correctIndex: 0,
                explanation: "Taking 30 seconds to connect makes the whole meeting flow better."
            },
            {
                prompt: "How might a Brazilian contact soften a 'no'?",
                options: [
                    "By slamming the door loudly.",
                    "With polite phrasing like 'let's see' or offering an alternative later.",
                    "By deleting the calendar."
                ],
                correctIndex: 1,
                explanation: "Kindness is prioritized; follow up warmly to confirm exact plans."
            },
            {
                prompt: "What tone lands best when reviewing creative work?",
                options: [
                    "Cold and mechanical.",
                    "Encouraging, collaborative, and specific.",
                    "Dismissive."
                ],
                correctIndex: 1,
                explanation: "Encouragement unlocks bold, creative problem-solving."
            }
        ]
    },
    {
        id: "ar-ae",
        code: "AE",
        language: "Arabic",
        nativeName: "العربية",
        region: "Middle East",
        country: "UAE & Middle East",
        formality: "Gracious, respectful, honors hospitality and titles",
        directness: "Diplomatic and courteous — avoid rushing trust",
        meetingStyle: "Hospitable, relational, thoughtful pacing",
        emailOpening: "As-salamu alaykum / Dear [Name], I hope this finds you well.",
        emailClosing: "With warm regards and appreciation, [Your Name]",
        officeRules: [
            "Open with gracious, respectful greetings and well-wishes.",
            "Respect regional weekend schedules and prayer times.",
            "Invest time in genuine trust before pushing firm closes.",
            "Dress and communicate with polished professionalism.",
            "Show visible respect to senior decision-makers.",
            "Keep written follow-ups warm, clear, and appreciative."
        ],
        keyPhrases: [
            {
                situation: "Opening an email",
                avoid: "Send contract.",
                prefer: "Dear [Name], I hope you and your team are well. Please find the draft attached.",
                note: "Gracious tone signals respect."
            },
            {
                situation: "Scheduling",
                avoid: "Call me Friday afternoon.",
                prefer: "Would Tuesday morning or Wednesday afternoon work best for your schedule?",
                note: "Respects local working week and prayer times."
            },
            {
                situation: "Negotiating",
                avoid: "Take it or leave it.",
                prefer: "We deeply value this partnership and are happy to explore terms that work for both sides.",
                note: "Hospitality and mutual respect guide strong deals."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "Why is hospitality and small talk vital before major discussions in the Middle East?",
                options: [
                    "Personal honor and trust are the foundation of lasting business.",
                    "People dislike agendas.",
                    "Topics cannot be written down."
                ],
                correctIndex: 0,
                explanation: "Genuine warmth transforms a transaction into a respected partnership."
            },
            {
                prompt: "What scheduling habit shows cultural respect with Middle Eastern clients?",
                options: [
                    "Booking over prayer times without asking.",
                    "Offering flexible slots mindful of local workweeks and holidays like Ramadan.",
                    "Insisting on midnight calls."
                ],
                correctIndex: 1,
                explanation: "Thoughtful scheduling signals deep care for your client."
            },
            {
                prompt: "How is a firm disagreement best expressed?",
                options: [
                    "Loudly and bluntly in public.",
                    "Calmly, diplomatically, and with respect for dignity.",
                    "Through sarcasm."
                ],
                correctIndex: 1,
                explanation: "Courtesy preserves both honor and momentum."
            }
        ]
    },
    {
        id: "it-it",
        code: "IT",
        language: "Italian",
        nativeName: "Italiano",
        region: "Europe",
        country: "Italy",
        formality: "Start with 'Lei' and polite titles until invited otherwise",
        directness: "Expressive, warm, appreciates style and clarity",
        meetingStyle: "Conversational, relationship-based, values thoughtful presentation",
        emailOpening: "Buongiorno [Name], spero stia bene.",
        emailClosing: "Cordiali saluti, [Your Name]",
        officeRules: [
            "Open with 'Buongiorno' / 'Buonasera' and polite tone.",
            "Present polished visuals and well-crafted documents.",
            "Allow time for conversation and personal rapport.",
            "Respect lunch hours and family-oriented evening boundaries.",
            "Avoid rushing decisions before trust is established.",
            "Follow up warmly with a clear summary of next steps."
        ],
        keyPhrases: [
            {
                situation: "First outreach",
                avoid: "Hey, buy this.",
                prefer: "Buongiorno [Name], le scrivo con piacere per condividere una breve proposta.",
                note: "Courtesy and polish make a great first impression."
            },
            {
                situation: "Following up",
                avoid: "Why the delay?",
                prefer: "Resto volentieri a disposizione per qualsiasi chiarimento.",
                note: "Graceful tone keeps dialogue warm."
            },
            {
                situation: "Reviewing design",
                avoid: "Looks boring.",
                prefer: "La struttura funziona bene — possiamo dare più respiro al titolo.",
                note: "Respects craft while offering direction."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "Why does visual and verbal polish carry extra weight in Italian business?",
                options: [
                    "Presentation reflects care, pride, and respect for the client.",
                    "Only font size matters.",
                    "Content is ignored."
                ],
                correctIndex: 0,
                explanation: "Thoughtful presentation instantly elevates credibility."
            },
            {
                prompt: "What does animated conversation during meetings usually indicate?",
                options: [
                    "People are angry and leaving.",
                    "Passion, engagement, and active interest in the topic.",
                    "Total disinterest."
                ],
                correctIndex: 1,
                explanation: "Expressive energy is a positive sign of investment."
            },
            {
                prompt: "How should you handle a first-time senior Italian client?",
                options: [
                    "Casual slang immediately.",
                    "Respectful 'Lei' form and warm courtesy.",
                    "One-word messages."
                ],
                correctIndex: 1,
                explanation: "Polite formality opens doors smoothly."
            }
        ]
    },
    {
        id: "nl-nl",
        code: "NL",
        language: "Dutch",
        nativeName: "Nederlands",
        region: "Europe",
        country: "Netherlands",
        formality: "Egalitarian, approachable, low hierarchy",
        directness: "Very direct, transparent, practical",
        meetingStyle: "Consensus-based, efficient, open to every voice",
        emailOpening: "Hallo [Name],",
        emailClosing: "Met vriendelijke groet, [Your Name]",
        officeRules: [
            "Say what you mean clearly and respectfully — skip heavy fluff.",
            "Expect honest feedback from every level of the team.",
            "Start and finish meetings strictly on time.",
            "Give people space to share opinions during consensus discussions.",
            "Honor work-life balance and part-time schedules.",
            "Write concise, pragmatic emails with clear asks."
        ],
        keyPhrases: [
            {
                situation: "Giving feedback",
                avoid: "Maybe possibly consider a tiny tweak...",
                prefer: "This part is unclear — let's simplify it to two bullets.",
                note: "Direct clarity is appreciated as efficient and honest."
            },
            {
                situation: "Making proposals",
                avoid: "Just trust leadership.",
                prefer: "Here are the trade-offs so the team can decide together.",
                note: "Supports egalitarian consensus ('polder model')."
            },
            {
                situation: "Ending calls",
                avoid: "Let's chat vaguely sometime.",
                prefer: "We're aligned on steps 1–3; I'll send the recap before 5 PM.",
                note: "Practical closure saves everyone time."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "When a Dutch colleague says 'I don't think that works' right away, what does it mean?",
                options: [
                    "They are being rude on purpose.",
                    "They value honesty and want to fix issues quickly together.",
                    "They refuse to collaborate."
                ],
                correctIndex: 1,
                explanation: "Dutch directness aims for clarity and fairness, not conflict."
            },
            {
                prompt: "Why do Dutch meetings invite input from juniors and seniors alike?",
                options: [
                    "Low hierarchy and group consensus build stronger buy-in.",
                    "Managers don't know the topic.",
                    "Minutes aren't allowed."
                ],
                correctIndex: 0,
                explanation: "Everyone expects to contribute thoughtfully to decisions."
            },
            {
                prompt: "What earns instant trust with Dutch clients?",
                options: [
                    "Over-promising with flashy buzzwords.",
                    "Transparency, realism, and punctuality.",
                    "Hidden fees."
                ],
                correctIndex: 1,
                explanation: "Honest expectations beat exaggerated sales talk."
            }
        ]
    },
    {
        id: "ru-ru",
        code: "RU",
        language: "Russian",
        nativeName: "Русский",
        region: "Eurasia",
        country: "Russia",
        formality: "Respectful — use formal 'Вы' with new contacts",
        directness: "Honest, serious, substance-first",
        meetingStyle: "Direct, analytical, values competence and loyalty",
        emailOpening: "Здравствуйте, [Name]!",
        emailClosing: "С уважением, [Your Name]",
        officeRules: [
            "Use formal address until invited to switch to informal.",
            "Focus on competence, proof, and realistic commitments.",
            "Don't mistake serious expressions for anger — warmth grows with trust.",
            "Be punctual and well-prepared with technical details.",
            "State terms and responsibilities unambiguously.",
            "Build trust through consistent follow-through."
        ],
        keyPhrases: [
            {
                situation: "Starting a call",
                avoid: "OMG super excited besties!!",
                prefer: "Good day [Name], thank you for joining. Let's review the key milestones.",
                note: "Calm seriousness signals professionalism."
            },
            {
                situation: "Giving updates",
                avoid: "Everything is 100% magical!",
                prefer: "Phase 1 is complete; Phase 2 has one dependency we are resolving today.",
                note: "Realistic honesty earns deep respect."
            },
            {
                situation: "Confirming scope",
                avoid: "We'll figure it out later.",
                prefer: "Let's document the exact deliverables so both teams stay aligned.",
                note: "Clear agreements prevent friction."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "If a Russian client looks serious and doesn't smile much on a first call, why?",
                options: [
                    "They definitely hate your proposal.",
                    "Reserved expressions are normal in serious business until personal trust forms.",
                    "Their screen is broken."
                ],
                correctIndex: 1,
                explanation: "Smiles tend to be saved for genuine warmth once rapport builds."
            },
            {
                prompt: "What earns the highest credibility with Russian teams?",
                options: [
                    "Deep competence, honesty, and keeping commitments.",
                    "Non-stop casual jokes.",
                    "Vague optimism."
                ],
                correctIndex: 0,
                explanation: "Substantive expertise speaks louder than hype."
            },
            {
                prompt: "Why is formal phrasing preferred initially?",
                options: [
                    "It conveys respect and professional boundaries.",
                    "Informal words are illegal.",
                    "It shortens the call."
                ],
                correctIndex: 0,
                explanation: "Starting formally shows maturity and tact."
            }
        ]
    },
    {
        id: "sv-se",
        code: "SE",
        language: "Swedish",
        nativeName: "Svenska",
        region: "Northern Europe",
        country: "Sweden",
        formality: "Calm, egalitarian, first-name friendly",
        directness: "Measured, polite, avoids loud confrontation",
        meetingStyle: "Consensus-driven, punctual, values calm balance",
        emailOpening: "Hej [Name],",
        emailClosing: "Vänliga hälsningar, [Your Name]",
        officeRules: [
            "Start and end meetings right on time.",
            "Keep tone calm, inclusive, and free of aggressive urgency.",
            "Include everyone's perspective before locking decisions.",
            "Respect 'fika' coffee breaks and family-friendly hours.",
            "Avoid bragging; highlight team outcomes modestly ('lagom').",
            "Send clear, balanced written follow-ups."
        ],
        keyPhrases: [
            {
                situation: "Raising an issue",
                avoid: "This is a total disaster!",
                prefer: "I noticed a small risk we should align on together before Friday.",
                note: "Calm framing keeps consensus strong."
            },
            {
                situation: "Sharing credit",
                avoid: "I single-handedly saved this.",
                prefer: "Thanks to the team's coordination, we hit the milestone cleanly.",
                note: "Modesty resonates deeply in Swedish culture."
            },
            {
                situation: "Setting deadlines",
                avoid: "Do it tonight.",
                prefer: "Would Thursday afternoon give everyone enough time to review?",
                note: "Respects balance and sustainable pace."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What does 'lagom' reflect in Swedish offices?",
                options: [
                    "Doing everything as loudly as possible.",
                    "Balance, moderation, and thoughtful sustainability.",
                    "Skipping every meeting."
                ],
                correctIndex: 1,
                explanation: "Measured, balanced collaboration builds lasting trust."
            },
            {
                prompt: "Why do Swedish teams value 'fika' (short coffee breaks)?",
                options: [
                    "It strengthens equality, trust, and informal problem-solving.",
                    "They dislike working.",
                    "It is required to use Wi-Fi."
                ],
                correctIndex: 0,
                explanation: "Moments of calm connection help teams align naturally."
            },
            {
                prompt: "How should you handle disagreements in Sweden?",
                options: [
                    "Interrupt forcefully to win.",
                    "Discuss calmly until the group finds a fair consensus.",
                    "Send angry all-caps notes."
                ],
                correctIndex: 1,
                explanation: "Calm dialogue gets stronger commitment than pressure."
            }
        ]
    },
    {
        id: "pl-pl",
        code: "PL",
        language: "Polish",
        nativeName: "Polski",
        region: "Central Europe",
        country: "Poland",
        formality: "Polite — use 'Pan/Pani' and titles until invited otherwise",
        directness: "Honest, practical, polite directness",
        meetingStyle: "Well-prepared, structured, values clarity and mutual respect",
        emailOpening: "Dzień dobry [Name],",
        emailClosing: "Z poważaniem / Pozdrawiam, [Your Name]",
        officeRules: [
            "Open with courteous 'Dzień dobry' before business.",
            "Come prepared with accurate facts and clear timelines.",
            "Respect formal titles until the other person suggests first names.",
            "Be punctual and communicate schedule changes early.",
            "Keep promises realistic — honesty builds loyalty.",
            "Acknowledge effort and precision genuinely."
        ],
        keyPhrases: [
            {
                situation: "First outreach",
                avoid: "Yo, need help.",
                prefer: "Dzień dobry, thank you for your time — I'd love to share a quick update.",
                note: "Polite openings set the right tone immediately."
            },
            {
                situation: "Giving feedback",
                avoid: "This is sloppy.",
                prefer: "The logic is clear; adjusting these two details will make it ready to ship.",
                note: "Respectful directness lands best."
            },
            {
                situation: "Following up",
                avoid: "Answer me.",
                prefer: "Gentle reminder on our draft — happy to clarify any point.",
                note: "Professional patience keeps goodwill strong."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "What do Polish professionals appreciate most in project updates?",
                options: [
                    "Over-the-top hype with vague dates.",
                    "Honest clarity, preparation, and polite respect.",
                    "Zero greeting and sudden demands."
                ],
                correctIndex: 1,
                explanation: "Sincere honesty paired with courtesy builds strong partnerships."
            },
            {
                prompt: "Why do Polish teams sometimes seem reserved initially?",
                options: [
                    "Politeness and trust deepen steadily over time.",
                    "They dislike international clients.",
                    "Email is discouraged."
                ],
                correctIndex: 0,
                explanation: "Once rapport is earned, loyalty and warmth are very strong."
            },
            {
                prompt: "When switching to first-name basis in Poland, who should initiate?",
                options: [
                    "The senior contact or host invites it.",
                    "Always use nicknames immediately.",
                    "Never greet anyone."
                ],
                correctIndex: 0,
                explanation: "Respecting that etiquette shows cultural awareness."
            }
        ]
    },
    {
        id: "tr-tr",
        code: "TR",
        language: "Turkish",
        nativeName: "Türkçe",
        region: "Eurasia",
        country: "Turkey",
        formality: "Respectful — use 'Bey' / 'Hanım' after first names",
        directness: "Warm, diplomatic, hospitality-driven",
        meetingStyle: "Relational, welcoming, honors respect and seniority",
        emailOpening: "Merhaba [Name] Bey/Hanım,",
        emailClosing: "Saygılarımla, [Your Name]",
        officeRules: [
            "Greet warmly and use respectful titles ('Bey' / 'Hanım').",
            "Make time for friendly rapport before jumping into terms.",
            "Show visible courtesy to senior decision-makers.",
            "Communicate disagreements gently and privately.",
            "Follow up warmly with clear written agreements.",
            "Appreciate hospitality and relationship milestones."
        ],
        keyPhrases: [
            {
                situation: "Addressing contacts",
                avoid: "Hey Ahmet!",
                prefer: "Merhaba Ahmet Bey, I hope your week is going well.",
                note: "Using 'Bey' / 'Hanım' shows immediate respect."
            },
            {
                situation: "Saying no",
                avoid: "No chance.",
                prefer: "That timing is challenging, though we would be glad to support next week.",
                note: "Graceful refusal keeps the relationship warm."
            },
            {
                situation: "Closing politely",
                avoid: "Later.",
                prefer: "Thank you for your warm cooperation. Best regards.",
                note: "Courtesy leaves a memorable impression."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "Why does sharing tea or friendly conversation before a meeting matter in Turkey?",
                options: [
                    "Hospitality builds trust before discussing business details.",
                    "It cancels the agenda.",
                    "Notes are forbidden beforehand."
                ],
                correctIndex: 0,
                explanation: "Personal trust turns deals into lasting alliances."
            },
            {
                prompt: "How do you show respect when writing a Turkish contact's name?",
                options: [
                    "Add 'Bey' or 'Hanım' politely until they say otherwise.",
                    "Skip their name completely.",
                    "Use ALL CAPS."
                ],
                correctIndex: 0,
                explanation: "This small gesture instantly signals cultural care."
            },
            {
                prompt: "How should tough feedback be shared?",
                options: [
                    "Bluntly in a group call.",
                    "Privately, respectfully, and with constructive options.",
                    "With sarcasm."
                ],
                correctIndex: 1,
                explanation: "Preserving dignity keeps collaboration strong."
            }
        ]
    },
    {
        id: "vi-vn",
        code: "VN",
        language: "Vietnamese",
        nativeName: "Tiếng Việt",
        region: "Southeast Asia",
        country: "Vietnam",
        formality: "Warm and respectful — honor age and seniority",
        directness: "Indirect and harmonious; protect face politely",
        meetingStyle: "Polite, collaborative, relationship-centered",
        emailOpening: "Xin chào [Name], I hope you are doing well.",
        emailClosing: "Trân trọng / Best regards, [Your Name]",
        officeRules: [
            "Open with a warm, respectful greeting.",
            "Give critical feedback privately to preserve harmony and face.",
            "Show courtesy and patience to senior stakeholders.",
            "Check understanding gently with open, encouraging questions.",
            "Respect lunch breaks and family-centered holidays (like Tết).",
            "Follow up with simple, encouraging written summaries."
        ],
        keyPhrases: [
            {
                situation: "Confirming understanding",
                avoid: "Did you fail to get it?",
                prefer: "Let's quickly recap the next two steps to make sure I explained clearly.",
                note: "Shares ownership and protects comfort."
            },
            {
                situation: "Gentle reminders",
                avoid: "You forgot again.",
                prefer: "Friendly reminder on tomorrow's review — let me know if I can help.",
                note: "Supportive tone gets faster action."
            },
            {
                situation: "Giving feedback",
                avoid: "This isn't good enough.",
                prefer: "Great progress so far! Could we refine this section together?",
                note: "Encouragement strengthens trust and quality."
            }
        ],
        culturalUnderstanding: [
            {
                prompt: "In Vietnam, why might a teammate smile politely instead of saying 'no' directly?",
                options: [
                    "To protect harmony and avoid making anyone uncomfortable.",
                    "They didn't listen.",
                    "They forgot the meeting."
                ],
                correctIndex: 0,
                explanation: "Ask gentle clarifying questions so everyone aligns comfortably."
            },
            {
                prompt: "What builds the strongest trust with Vietnamese colleagues?",
                options: [
                    "Patience, warmth, and consistent respectful follow-through.",
                    "Loud pressure in group chats.",
                    "Ignoring local holidays."
                ],
                correctIndex: 0,
                explanation: "Warm respect creates deep loyalty and smooth teamwork."
            },
            {
                prompt: "How should mistakes be addressed?",
                options: [
                    "Publicly in front of managers.",
                    "Privately, calmly, and framed as shared learning.",
                    "Through sarcastic jokes."
                ],
                correctIndex: 1,
                explanation: "Preserving dignity keeps confidence and openness high."
            }
        ]
    }
];

export function getLanguageById(id: string | null | undefined): CoachingLanguage {
    return (
        COACHING_LANGUAGES.find(lang => lang.id === id) ?? COACHING_LANGUAGES[0]
    );
}
