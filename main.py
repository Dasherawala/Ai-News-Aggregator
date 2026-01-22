from app.daily_runner import run_daily_pipeline


def main(hours: int = 168, top_n: int = 10):
    return run_daily_pipeline(hours=hours, top_n=top_n)


if __name__ == "__main__":
    import sys

    hours = 168
    top_n = 10

    try:
        if len(sys.argv) > 1:
            hours = int(sys.argv[1])
        if len(sys.argv) > 2:
            top_n = int(sys.argv[2])
    except ValueError:
        print("Error: hours and top_n must be integers.")
        exit(1)

    result = main(hours=hours, top_n=top_n)

    # Safely check result
    success = result.get("success", False) if isinstance(result, dict) else False

    exit(0 if success else 1)
