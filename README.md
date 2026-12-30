<p align="center">
  <img src="assets/job-buddy.webp" width="420" alt="A single flowing ink line draws a CV, folds into a paper plane that flies off, then settles into a tick inside a circle">
</p>

<h1 align="center">Job Buddy</h1>

<p align="center"><b>Find jobs that fit your CV, choose the ones you like, and let Claude fill in the forms.</b></p>

You don't need to know how to code. You talk to Claude in normal sentences, and it does the boring part.

## How it works

1. **You add your CV** and answer a few questions, once.
2. **Claude searches six job boards** and shows you 10 to 15 jobs that fit.
3. **You choose** which ones to apply for. Nothing is sent for a job you didn't pick.
4. **Claude fills in the forms** in your browser, attaches your CV, writes a short letter where there's room, and sends them.
5. **You get a report:** what was sent, what needs you, and what was skipped and why.

## What you need

- A **paid Claude plan** (Pro or higher)
- The **[Claude desktop app](https://claude.com/download)** for Mac or Windows
- **Google Chrome** with the **[Claude in Chrome](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn)** extension, signed in to the same Claude account
- Your **CV as a PDF**

It also uses Python, a free program that many computers already have. If yours doesn't, Claude will help you install it.

**On Windows?** The job search has been tested there, but the full process with the Claude app and Chrome has only been tried on a Mac so far. If something doesn't work, please open an issue.

## Set it up

1. On this page, click the green **Code** button, then **Download ZIP**.
2. Open the downloaded file to unzip it, and put the folder somewhere easy to find, such as Documents.
3. Put your CV in the **my-data** folder inside it.
4. Open the Claude desktop app, go to the **Code** tab, start a new session and choose the folder you just unzipped.
5. Type this and press Enter:

   > Help me find a job

Claude takes it from there. It asks before doing certain things, such as running the search or using a website. That's normal: read what it says, and allow it if you're happy with it.

## Things you can say

- "Find me remote marketing jobs in Spain"
- "I'm a developer, but I'd also like to see product manager jobs"
- "Apply to 1, 4 and 7"
- "Skip number 3, I've already applied there"
- "Don't give out my phone number unless a form insists"
- "Search again and only show me new jobs"
- "Which applications are still waiting for me?"

## What it won't do

- **Apply without your OK.** You approve the list first.
- **Make things up.** It only uses your CV and your own answers. If a job needs 8 years of experience and you have 6, it tells you and skips it.
- **Do "I'm not a robot" checks, or create accounts and passwords.** Those stay with you.

Claude can still make mistakes, and applications go out in your name. For the first few, ask it to **"stop before you press submit"** so you can look them over.

## Your privacy

Your CV, answers and history are saved in the **my-data** folder on your computer. Job Buddy has no server of its own and collects nothing.

Your information does go to two places: Claude, which reads your CV to do the work, and the employers you apply to. Empty **my-data** before sharing the folder with anyone.

## Something not working?

| Problem | Try this |
|---|---|
| Claude can't connect to Chrome | Open Chrome, click the Claude icon, and sign in with the same account as the desktop app. Restarting Chrome can help too. |
| Claude can't attach your CV | Check that the PDF is in the **my-data** folder. |
| A site blocks the form | Ask Claude for your answers to paste, and finish that one yourself. |
| Too few jobs | Ask Claude to add more job titles or locations. |
| Claude doesn't seem to know about Job Buddy | Check that you chose the folder that has **my-data** directly inside it. |

## Where the jobs come from

[Himalayas](https://himalayas.app), [Jobicy](https://jobicy.com), [Remotive](https://remotive.com), [Remote OK](https://remoteok.com), [Arbeitnow](https://www.arbeitnow.com) and [We Work Remotely](https://weworkremotely.com). Thank you to all of them for sharing their listings.

Most of these jobs are remote, and many are in tech. LinkedIn and Indeed aren't included, because they restrict automated tools and using one could put your account at risk.

## For developers

- [`jobs.py`](jobs.py) fetches, filters and ranks. It's one file with no dependencies, for Python 3.9 or later. Run `python3 jobs.py test` for the self-check.
- [`.claude/skills/job-buddy/SKILL.md`](.claude/skills/job-buddy/SKILL.md) tells Claude how to run the process.
- [`profile.example.json`](profile.example.json) shows the settings.
- To add a job board, write a function that yields `job(...)` and add it to `PER_QUERY` or `ONCE`.
- Results are kept for 6 hours, because Remotive asks for no more than about four fetches a day. Please keep that, along with the links back to each board: they ask for credit.

Ideas and fixes are welcome.

## Licence

[MIT](LICENSE): free to use, change and share.

Job Buddy is an independent project. It isn't made or endorsed by Anthropic or by any of the job boards.
