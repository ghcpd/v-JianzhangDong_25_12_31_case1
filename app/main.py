import sys
from config.config import DATA_FILE
from app.data_loader import load_data
from app.statistics import calculate_average
from app.utils import print_result

def main() -> None:
    data = load_data(DATA_FILE)
    avg = calculate_average(data, "score")
    print_result("Average score", avg)

if __name__ == "__main__":
    main()
