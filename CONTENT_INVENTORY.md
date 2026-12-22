# Content inventory

What the site held before the five-book library, and where each part is now. Written by `node tools/legacy/inventory.cjs`; do not edit by hand.

## Decision

The five books cannot replace the repository completely. They cover every syllabus line, but the older tools hold 14,043 questions that are not in the books, and some tools do a job a book cannot do (GRE tests, trackers, vocabulary drills). So the books are the backbone, the unique questions sit under the matching chapter, and only tools with their own job stay on the shelf.

- Books: 5 volumes, 71 chapters, 4,183 questions.
- Older tools: 20,473 questions read. 2,061 were already in the books, 4,369 repeated between tools, 14,043 added to the library's question bank.
- Flashcards carried over: 4,254.
- Kept as tools: 13. Merged: 24. TFP coursework moved to a small separate link: 4. Archived: 1.

## Removed

Nothing. No file, question or saved record was deleted. Merged tools still open at their old addresses, on the "Earlier apps" shelf.

What moved is questions and flashcards. The merged tools' own notes and tables were not copied; the book chapters cover the same subjects, and the old pages can still be read.

## Answer keys

- 133 questions have no answer in any tool. They are shown without marking and never used in a test.
- 391 have tools disagreeing with each other, and 4,218 come from tools with a higher error rate. Both are marked "মিলিয়ে নিন" and are left out of custom tests.
- "Wrong keys" below counts the questions a tool shares with the books where its key differs from the book's (120 conflicts in all, listed in `tools/legacy/report.json`).

## Tool by tool

| Tool | Module ID | Subject | Questions | Also in books | Only here | Wrong keys / compared | Now | Why |
|---|---|---|---:|---:|---:|---:|---|---|
| BCS প্রস্তুতি প্ল্যাটফর্ম — ৪৪-৫০তম | `exam-simulator` | Question Bank — Previous Year Questions | 1,000 | 481 | 86 | 5/472 | রাখা | ৪৪–৫০তম বিসিএসের পূর্ণ সেট, নিজস্ব টাইমার ও ইতিহাস। প্রশ্নগুলো লাইব্রেরিতেও আছে। |
| বাংলা ভাষা | `bangla-uttaran-system` | Question Bank — Previous Year Questions | 434 | 176 | 134 | 4/175 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| বাংলা সাহিত্য | `bangla-uttaran-app` | Question Bank — Previous Year Questions | 509 | 178 | 164 | 0/177 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| English Language | `english-language` | Question Bank — Previous Year Questions | 690 | 132 | 359 | 4/131 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| English Literature | `english-literature` | Question Bank — Previous Year Questions | 209 | 28 | 75 | 0/28 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| বাংলাদেশ বিষয়াবলি | `bangladesh-affairs` | Question Bank — Previous Year Questions | 485 | 66 | 212 | 4/66 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| আন্তর্জাতিক বিষয়াবলি | `international-affairs` | Question Bank — Previous Year Questions | 686 | 63 | 392 | 1/61 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| ভূগোল | `geography` | Question Bank — Previous Year Questions | 235 | 37 | 121 | 1/37 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| সাধারণ বিজ্ঞান | `science-quiz` | Question Bank — Previous Year Questions | 460 | 67 | 190 | 3/65 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| গণিত | `math` | Question Bank — Previous Year Questions | 520 | 131 | 236 | 0/130 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| কম্পিউটার ও তথ্য প্রযুক্তি | `ict` | Question Bank — Previous Year Questions | 197 | 34 | 107 | 0/34 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| নৈতিকতা, মূল্যবোধ ও সুশাসন | `morality` | Question Bank — Previous Year Questions | 111 | 41 | 44 | 4/41 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| লাল নীল দীপাবলি | `lal-neel-dipaboli` | Bangla Language & Literature | 97 | 2 | 93 | 0/2 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| বাংলা ভাষা ও সাহিত্য জিজ্ঞাসা | `bangla-bhasha-sahitya` | Bangla Language & Literature | 157 | 1 | 156 | 0/1 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| বাংলা ভাষা ও সাহিত্য — স্টাডি অ্যাপ | `bangla-sahitya-study-app` | Bangla Language & Literature | 2,536 | 206 | 2,025 | 22/205 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| শব্দভাণ্ডার | `vocab-mastery-bcs` | English Language & Literature | – | – | – | – | রাখা | শব্দভান্ডারের নিজস্ব রিভিশন ধাপ; বইয়ে এত শব্দ নেই। |
| BCS English Literature | `english-literature-master` | English Language & Literature | 629 | 3 | 248 | 0/3 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| ইংরেজি কমান্ড | `bcs-english-command` | English Language & Literature | 1,640 | 57 | 209 | 3/57 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| ইংরেজি ভাষা ও সাহিত্য | `english-lang-lit-study-app` | English Language & Literature | 1,711 | 64 | 206 | 3/64 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| বাজেট FY2026-27 | `budget-2026-27` | Bangladesh Affairs | 129 | 0 | 129 | – | রাখা | বাজেটের বিস্তারিত ড্যাশবোর্ড; বইয়ে সারাংশ আছে। |
| সংবিধানের বেসিক পাঠ | `bangladesh-constitution-master` | Bangladesh Affairs | – | – | – | – | রাখা | অনুচ্ছেদ ধরে সংবিধান; বইয়ে শুধু পরীক্ষার অংশ। |
| বাংলাদেশ বিষয়াবলি — ওয়ার্কস্টেশন | `bangladesh-affairs-study-app` | Bangladesh Affairs | 1,830 | 40 | 1,529 | 3/40 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| আন্তর্জাতিক বিষয়াবলি | `international-affairs-study-app` | International Affairs | 1,009 | 20 | 777 | 0/20 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| গণিতের শর্ট টেকনিক | `math-short-technique` | Mathematical Reasoning & Mental Ability | – | – | – | – | রাখা | শর্টকাট কৌশলের আলাদা সংগ্রহ। |
| গণিত — স্টাডি সিস্টেম | `math-mental-ability-study-system` | Mathematical Reasoning & Mental Ability | 1,425 | 92 | 1,172 | 1/92 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| কম্পিউটার — স্টাডি সিস্টেম | `computer-ict-study-system` | Computer & Information Technology | 740 | 0 | 726 | – | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| নৈতিকতা, মূল্যবোধ ও সুশাসন (৪৬তম বিসিএস) | `ethics-values-governance-46th-bcs` | Ethics, Values & Good Governance | 100 | 0 | 95 | – | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| ভূগোল — স্টাডি অ্যাপ | `geography-study-app` | Geography, Environment & Disaster Management | 679 | 9 | 598 | 3/9 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| সাধারণ বিজ্ঞান (৪৬তম বিসিএস) | `general-science-46th-bcs` | General Science | 864 | 20 | 670 | 2/20 | মেশানো | প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে। |
| BCS Preliminary — মাস্টার ট্র্যাকার | `prelim-master-tracker` | Syllabus | – | – | – | – | রাখা | ব্যক্তিগত প্রস্তুতির হিসাব। |
| BCS Written — সিলেবাস ইন্টেলিজেন্স সিস্টেম | `written-syllabus-intelligence` | Syllabus | – | – | – | – | রাখা | লিখিত সিলেবাস ও নিজের অগ্রগতি। |
| ৫০তম বি.সি.এস — যোগ্যতা বিশ্লেষণ | `bcs50-eligibility` | BCS Support Tools | – | – | – | – | আর্কাইভ | ৫০তম বিসিএসের যোগ্যতা যাচাই; সময় পেরিয়ে গেছে। |
| Word Smart | `word-smart-vocabulary` | Vocabulary | – | – | – | – | রাখা | IBA ও ব্যাংকের জন্য Word Smart শব্দ। |
| খায়রুলের অ্যাডভান্সড ম্যাথ | `khairul-advanced-math` | Math | – | – | – | – | রাখা | ব্যাংক গণিতের বিস্তারিত সমাধান। |
| GRE Big Book · ব্যাংক ও IBA প্রস্তুতি | `gre-big-book` | Verbal, Quantitative & Analytical · BB AD & IBA MBA | – | – | – | – | রাখা | ২৭টি পূর্ণ GRE টেস্ট; বইয়ে নেই। |
| সিনিয়র অফিসার — সমাধান ও মডেল টেস্ট | `senior-officer-study` | Senior Officer — Solved Paper | 100 | 0 | 100 | – | রাখা | সিনিয়র অফিসার সমাধান ও টেস্ট; চাবিসহ প্রশ্ন লাইব্রেরিতেও আছে। |
| ইমার্জেন্সি এক্সাম টিউটর | `tfp502-exam-tutor` | TFP 502 (New Media and Society) | – | – | – | – | আলাদা | পরীক্ষার প্রস্তুতির বাইরে; মূল লাইব্রেরি থেকে সরিয়ে ছোট লিংকে। |
| বাংলা স্টাডি গাইড — ইন্টারঅ্যাকটিভ | `tfp502-study-guide` | TFP 502 (New Media and Society) | – | – | – | – | আলাদা | পরীক্ষার প্রস্তুতির বাইরে; মূল লাইব্রেরি থেকে সরিয়ে ছোট লিংকে। |
| এক্সাম প্রেপ (বিকল্প) | `tfp503-exam-prep-alt` | TFP 503: Television Criticism | – | – | – | – | আলাদা | পরীক্ষার প্রস্তুতির বাইরে; মূল লাইব্রেরি থেকে সরিয়ে ছোট লিংকে। |
| অটিউর টাইপ — টাইপিং প্র্যাকটিস | `tfp-typing-test` | TFP Typing Practice | – | – | – | – | আলাদা | পরীক্ষার প্রস্তুতির বাইরে; মূল লাইব্রেরি থেকে সরিয়ে ছোট লিংকে। |
| প্রতিরক্ষা মন্ত্রণালয় — সহকারী পরিচালক | `mod-ad-study` | Ministry of Defence — Assistant Director | 970 | 89 | 772 | 6/88 | রাখা | MoD এডির নিজস্ব গাইড ও মক টেস্ট। |
| পেট্রোবাংলা — সহকারী ব্যবস্থাপক (প্রশাসন) | `petrobangla-am-study` | Petrobangla — Assistant Manager (Administration) | 321 | 24 | 285 | 3/24 | রাখা | পেট্রোবাংলা এএম গাইড ও মক টেস্ট। |
