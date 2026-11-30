from os.path import join, dirname, realpath 

def load_data(file_name:str)->tuple:
    with open(
                join(dirname(realpath(__file__)), file_name), "r", encoding="utf-8"
            ) as file:
        data = [list(map(int,line.split()[1:])) for line in file.read().split('\n')]
        return tuple(zip(data[0], data[1]))


if __name__ == "__main__":
    print(load_data("test.txt"))