import multiprocessing
import sys
import time

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


def cpu_worker(worker_id: int, duration: float, stop_event: multiprocessing.Event) -> None:
    """Executa operações matemáticas contínuas para manter o núcleo ocupado."""
    end_time = time.perf_counter() + duration
    acc = 0.0

    while not stop_event.is_set() and time.perf_counter() < end_time:
                                              # Bloco interno para evitar excesso de chamadas time.perf_counter()
        for i in range(1, 250_000):
            acc += (i * 1.0000001) ** 0.5
                                                # Evita crescimento 
        if acc > 1e12:
            acc = acc % 1e6


def read_positive_float(prompt: str) -> float:
    while True:
        try:
            value = float(input(prompt).strip().replace(",", "."))
            if value > 0:
                return value
            print("Digite um valor maior que zero.")
        except ValueError:
            print("Entrada inválida. Digite um número (ex.: 15 ou 2.5).")


def read_worker_count(max_cores: int) -> int:
    while True:
        raw = input(f"Quantidade de processos [1-{max_cores}, Enter = todos]: ").strip()
        if raw == "":
            return max_cores
        if raw.isdigit():
            workers = int(raw)
            if 1 <= workers <= max_cores:
                return workers
        print(f"Digite um número inteiro entre 1 e {max_cores}, ou pressione Enter.")


def monitor_progress(duration: float, stop_event: multiprocessing.Event) -> None:
    """Exibe progresso e telemetria básica no terminal principal."""
    start = time.perf_counter()
    while not stop_event.is_set():
        elapsed = time.perf_counter() - start
        remaining = max(0.0, duration - elapsed)
        if remaining <= 0:
            break

        if HAS_PSUTIL:
            cpu_total = psutil.cpu_percent(interval=None)
            freq = psutil.cpu_freq()
            freq_str = f" | {freq.current:.0f} MHz" if freq and freq.current else ""
            print(
                f"\rProgresso: {elapsed:5.1f}s / {duration:.1f}s "
                f"(restam {remaining:5.1f}s) | CPU: {cpu_total:5.1f}%{freq_str}   ",
                end="",
                flush=True,
            )
        else:
            print(
                f"\rProgresso: {elapsed:5.1f}s / {duration:.1f}s "
                f"(restam {remaining:5.1f}s)   ",
                end="",
                flush=True,
            )
        time.sleep(1.0)
    print()


def stop_processes(processes: list[multiprocessing.Process], stop_event: multiprocessing.Event) -> None:
    stop_event.set()
    for p in processes:
        p.join(timeout=2.0)
    for p in processes:
        if p.is_alive():
            p.terminate()
            p.join(timeout=1.0)


def main() -> None:
    max_cores = multiprocessing.cpu_count() or 1
    print(f"Núcleos lógicos detectados: {max_cores}")
    if not HAS_PSUTIL:
        print("Dica: instale 'psutil' (pip install psutil) para ver uso de CPU e frequência ao vivo.")

    duration = read_positive_float("Duração do teste em segundos: ")
    workers = read_worker_count(max_cores)

    stop_event = multiprocessing.Event()
    processes: list[multiprocessing.Process] = []

    if HAS_PSUTIL:
        psutil.cpu_percent(interval=None)  # Inicializa leitura diferencial

    start_time = time.perf_counter()
    print(f"\nIniciando teste com {workers} processo(s) por {duration:.1f}s. Pressione Ctrl+C para parar.\n")

    try:
        for idx in range(workers):
            p = multiprocessing.Process(
                target=cpu_worker,
                args=(idx, duration, stop_event),
                name=f"cpu-stress-{idx}",
            )
            p.start()
            processes.append(p)

        monitor_progress(duration, stop_event)

        for p in processes:
            p.join()

    except KeyboardInterrupt:
        print("\nInterrupção detectada (Ctrl+C). Encerrando processos com segurança...")
        stop_processes(processes, stop_event)
    except Exception as exc:
        print(f"\nErro inesperado: {exc}")
        stop_processes(processes, stop_event)
        sys.exit(1)

    elapsed_total = time.perf_counter() - start_time
    print(f"Teste finalizado em {elapsed_total:.2f}s.")


if __name__ == "__main__":
    main()