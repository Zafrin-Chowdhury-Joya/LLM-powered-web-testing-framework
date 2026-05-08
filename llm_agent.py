import base64
import os
from groq import Groq

# Initialize Groq Client
client = Groq(
    api_key=("GROQ_API_KEY")
)

def encode_image(image_path):
    """Encode image to base64."""

    if not os.path.exists(image_path):
        return None

    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def generate_bug_report(text_logs, screenshot_path):

    base64_image = encode_image(screenshot_path)

    prompt = f"""
You are a Senior Software Quality Assurance Engineer and Security Analyst.

You specialize in:
- Functional Testing
- Performance Testing
- Load Testing
- Security Testing
- SEO Testing
- Accessibility Testing
- Visual/UI Testing
- Cross-Browser Testing

Below are the automated test logs:

{text_logs}

A screenshot of the tested webpage is also attached.

==================================================
YOUR TASK
==================================================

1. Analyze the logs and screenshot carefully.

2. Detect:
- Broken UI
- Blank/loading sections
- Hidden elements
- Layout/rendering issues
- Accessibility issues
- Security vulnerabilities
- Performance bottlenecks

3. Correlate:
- Lighthouse metrics
- Load testing metrics
- Visual rendering problems

4. Determine root causes behind failures.

==================================================
IMPORTANT OUTPUT STYLE
==================================================

FIRST:
Generate an OVERALL SUMMARY report.

Start with:

Bug Report

Then generate category-wise analysis sections:

Functional
Security
Performance
Load Testing
SEO
Accessibility
Visual/UI
Conclusion

Inside each section:
- Explain findings
- Explain impact
- Add analysis
- Add suggested fixes

==================================================
AFTER THE OVERALL SUMMARY
==================================================

Leave proper spacing.

THEN generate:

STRUCTURED BUG REPORTS

Each identified issue must follow this exact structure.

==================================================
STRUCTURED BUG FORMAT
==================================================

Title:
[Category] Short descriptive issue title

Environment:
Browser:
OS:
Resolution:

Description:
Clearly explain:
- What failed
- User impact
- Business impact

Steps to Reproduce:
1.
2.
3.

Actual Result:
Describe current behavior using logs and screenshot.

Expected Result:
Describe expected correct behavior.

Priority:
Critical / High / Medium / Low

Severity:
S1-Blocker / S2-Major / S3-Moderate / S4-Minor

Suggested Fix:
Provide realistic technical fix.

Root Cause:
Explain technical reason behind issue.

==================================================
CATEGORIES TO COVER
==================================================

- Functional
- Security
- Performance
- Load Testing
- SEO
- Accessibility
- Cross-Browser
- Visual/UI

==================================================
SPECIAL INSTRUCTIONS
==================================================

1. If screenshot shows blank/loading page:
Mention it under:
- Functional
- Visual/UI

2. If performance is poor:
Analyze:
- LCP
- Speed Index
- TBT
- Lighthouse score

3. If security headers missing:
Explain risks clearly.

4. If accessibility issues found:
Explain screen-reader/user impact.

5. Prioritize:
- 403 errors
- Broken rendering
- Slow loading
- Missing security headers
- Accessibility failures

6. If load testing metrics exist:
Create a dedicated "Load Testing" section including:
- Total requests
- Throughput
- Average response time
- Error rate
- System behavior under concurrent users
7. Create a dedicated "Cross-Browser Testing" section.

Analyze results separately for:
- Chromium
- Firefox
- WebKit

For each browser mention:
- performance issues
- rendering issues
- accessibility findings
- missing forms
- visual/UI problems

If all browsers behave similarly, explicitly mention:
"Application behavior is consistent across all tested browsers."

If issues differ by browser, clearly mention:
- browser-specific compatibility issue
- rendering inconsistency
- browser-specific failure

==================================================
FINAL REQUIREMENTS
==================================================

- Use clean professional formatting
- Do NOT use markdown bullet points (*)
- Avoid excessive markdown symbols
- Use readable QA report structure
- Use professional QA language
- Make the report look enterprise-level
- Keep spacing clean and readable
- Make the overall summary detailed
- Then provide structured bug reports separately
Formatting Requirements:
1. Do not use '*' anywhere in the report.
2. Do not use markdown bullet points.
3. Use plain structured headings only.
4. Keep spacing professional and readable.
5. Generate clean report-style formatting.
"""

    try:

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]

        # Attach screenshot if available
        if base64_image:
            messages[0]["content"].append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64_image}"
                    },
                }
            )

        chat_completion = client.chat.completions.create(

            # Vision-capable model
            model="meta-llama/llama-4-scout-17b-16e-instruct",

            messages=messages,

            temperature=0.1,

            max_tokens=4096
        )

        return chat_completion.choices[0].message.content

    except Exception as e:
        return f"Error generating report with Groq: {e}"