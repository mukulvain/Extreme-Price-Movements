import gzip
import csv

file_type = "Orders"
stocks = "NSE50_2019"
stocks_file = stocks + ".csv"
date = "08042020"
input_file = f"{file_type}/CASH_{file_type}_{date}.DAT.gz"
output_file = f"{file_type}/CASH_{file_type}_{date}_{stocks}1.DAT.gz"

def get_symbols():
    symbols = []
    with open(stocks_file, "r") as file:
        reader = csv.reader(file)
        next(reader)
        for line in file:
            symbols.append(line.strip())
    return symbols

symbols = get_symbols()

if file_type == "Orders":
    with gzip.open(input_file, "rt") as fin, gzip.open(output_file, "wt") as fout:
        for line in fin:
            if line[38:48] in symbols:
                fout.write(line)

elif file_type == "Trades":
    with gzip.open(input_file, "rt") as fin, gzip.open(output_file, "wt") as fout:
        for line in fin:
            if line[36:46] in symbols:
                fout.write(line)
