def generate_html_report(report_text, filename="report.html"):
    html_content = f"""
    <html>
    <head>
        <title>QA Test Report</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f4f4;
                padding: 40px;
            }}

            .container {{
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0px 0px 10px rgba(0,0,0,0.1);
            }}

            h1 {{
                color: #2c3e50;
            }}

            pre {{
                white-space: pre-wrap;
                font-size: 14px;
            }}
        </style>
    </head>

    <body>
        <div class="container">
            <h1>AI QA Testing Report</h1>
            <pre>{report_text}</pre>
        </div>
    </body>
    </html>
    """

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    print("HTML report generated successfully!")