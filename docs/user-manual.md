# User Manual — SevaMitra AI

> **Advisory Notice:** SevaMitra AI is an informational assistant only. It helps citizens discover schemes, check eligibility, and prepare documents, and **never submits government applications**. Never enter Aadhaar, PAN, or bank account numbers anywhere in the app.

---

## For Citizens

1. **Choose Your Language (English, Telugu, Hindi):**
   Use the **Language** selector in the top-right header at any time to switch between **English**, **తెలుగు**, and **हिन्दी**.
2. **Describe Your Need (`Home`):**
   Type your situation in plain language (for example, *"I am a farmer and my crop failed"*) or click one of the four quick category tiles (**Farmers**, **Students**, **Women**, **Senior Citizens**). Review the advisory summary and ranked schemes—each card shows a **Sample data** badge (for demo records), relevance percentage, match reason, `source_url`, and `last_verified`.
3. **Optional Profile & Location (`Profile`):**
   Enter non-sensitive details (`occupation`, `age`, `gender`, `social category`, `income band`, `state`, `district`, `mandal`, and seasonal crop damage). Tick the consent checkbox to save your profile for this session, or click **Delete Saved Profile** at any time to erase it.
4. **Browse & Filter Schemes (`Results`):**
   Filter all available schemes by category and open any scheme for full details.
5. **Deterministic Eligibility Check (`Scheme Detail`):**
   View every eligibility criterion clearly marked with symbols and text (`✓ Met`, `✗ Unmet`, `? Unknown`). If any fields show `? Unknown`, fill them in inline and click **Re-check Eligibility**.
6. **Personalised Document Checklist (`Checklist`):**
   Select one or more schemes to generate a de-duplicated list of required documents, tick off items as you gather them, and click **Download Checklist (.txt)**.
7. **Unified Action Plan & Multilingual PDF (`Action Plan`):**
   Select your target schemes and click **Generate Action Plan** to view eligibility, documents, local permissions/NOCs, and ordered steps in one view. Click **Download Multilingual PDF** to download a shaped English, Telugu, or Hindi PDF.
8. **Feedback & Escalation (`Feedback`):**
   Report incorrect scheme data, ask an eligibility question, or submit a support escalation without sharing sensitive IDs.

---

## For Administrators (`Admin`)
1. Open **Admin** and sign in with your administrator credentials (`username` and `password` from `.env`).
2. Use the **Schemes** and **Permissions** tabs to review, add (validated JSON), or remove records.
3. Use the **Feedback Queue** tab to triage citizen items (`Open` -> `In Review` -> `Resolved`).
