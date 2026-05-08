import subprocess
import re


class LoadTester:

    def __init__(self, test_plan):
        self.test_plan = test_plan

    def run(self):

        print("Running JMeter load test...")

        try:

            result = subprocess.run(
                [
                    "jmeter",
                    "-n",
                    "-t",
                    self.test_plan,
                    "-l",
                    "results.jtl"
                ],
                capture_output=True,
                text=True
            )

            output = result.stdout + result.stderr

            print("========== JMeter Output ==========")
            print(output)

            # Extract only summary lines
            summary_lines = re.findall(
                r"summary .+",
                output
            )

            print("SUMMARY LINES:", summary_lines)

            if summary_lines:

                last_summary = summary_lines[-1]

                print("LAST SUMMARY:", last_summary)

                numbers = re.search(
                    r"(\d+).*?=\s*([\d.]+)/s.*?Avg:\s*(\d+).*?Min:\s*(\d+).*?Max:\s*(\d+).*?Err:\s*(\d+)",
                    last_summary
                )

                if numbers:

                    total_requests = numbers.group(1)
                    throughput = numbers.group(2)
                    avg_response = numbers.group(3)
                    min_response = numbers.group(4)
                    max_response = numbers.group(5)
                    errors = numbers.group(6)

                    return {
                        "load_test_status": "completed",
                        "total_requests": total_requests,
                        "throughput_per_second": throughput,
                        "average_response_time_ms": avg_response,
                        "minimum_response_time_ms": min_response,
                        "maximum_response_time_ms": max_response,
                        "error_count": errors
                    }

            return {
                "load_test_status": "completed_but_no_metrics_found",
                "raw_output": output
            }

        except Exception as e:

            return {
                "load_test_status": "failed",
                "error": str(e)
            }