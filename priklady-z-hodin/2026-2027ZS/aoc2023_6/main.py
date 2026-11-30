from os.path import join, dirname, realpath 
from math import ceil, floor
import functools
from time import perf_counter

def mereni_casu(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        vysledek = func(*args, **kwargs)
        end = perf_counter()
        print(f"Cas zpracovani {func.__qualname__}: {end-start}s")
        return vysledek
    return wrapper

def load_data(file_name:str, second_part:bool = False)->tuple:
    with open(
                join(dirname(realpath(__file__)), file_name), "r", encoding="utf-8"
            ) as file:
        data = [
            list(
            map(int,line.split()[1:]) if not second_part else [int("".join(line.split()[1:]))]
            ) for line in file.read().split('\n')]
        return tuple(zip(data[0], data[1]))

@mereni_casu
def solution_1(time:int, record_distance:int)->int:
    longer_runs = 0
    for i in range(1, time):
        distance = i*(time-i)
        if distance>record_distance: longer_runs+=1
    return longer_runs

@mereni_casu
def solution_2(time:int, record_distance:int)->int:
    #Vzdalenost (d) rovná se x*(time-x) 
    #d>record_distance 
    #x*(time-x)>d
    #-x^2+Tx>d
    #x^2-Tx+d<0
    #discriminant = (-time)^2-4(1)(d) = time^2-4d
    # x_1 = (time-discriminant**1/2)/2, x_2 = (time+discriminant**1/2)/2
    discriminant = time * time - 4 * record_distance
    if discriminant <= 0:
        return 0

    sqrt_d = discriminant**(1/2)
    r1 = (time - sqrt_d) / 2
    r2 = (time + sqrt_d) / 2

    min_hold = floor(r1) + 1
    max_hold = ceil(r2) - 1

    return max_hold - min_hold + 1
    

if __name__ == "__main__":
    data = load_data("data.txt", True)
    result_1 = 1
    result_2 = 1
    for race in data:
        result_1*=solution_1(*race)
        result_2*=solution_2(*race)
    print(result_1)
    print(result_2)