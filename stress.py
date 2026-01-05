0import multiprocessing
import time

def cpu_stress_test(duration):
    print(f"Teste de estresse iniciado para {duration} segundos.")
    end_time = time.time() + duration
    while time.time() < end_time:                               #Pré-config 
        
        _ = 0
        for i in range(1000000):
            _ += (i ** 2) ** 0.5                                                                       

def main():
    duration = int(input("Digite a duração do teste de estresse em segundos: "))    #tempo 
    num_cores = multiprocessing.cpu_count()
    print(f"Número de núcleos disponíveis: {num_cores}")
    
    processes = []                                                              #tempo definido 
    
    for _ in range(num_cores):
        p = multiprocessing.Process(target=cpu_stress_test, args=(duration,))    #processo para cada núcleo
        processes.append(p)
        p.start()

    for p in processes:
        p.join()
    
    print("Teste de estresse concluído.")                                      #Fim

if __name__ == "__main__":
    main()
