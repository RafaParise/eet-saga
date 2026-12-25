#!/usr/bin/env python3
"""telemetria_weidu.py - monitora memória e duração de etapas da instalação Weidu.

Telemetria em JSONL (uma linha por evento):
  {"evento": "inicio", "passo": "nome_passo", "timestamp": "...", "pid": 12345}
  {"evento": "pico_memoria", "passo": "nome_passo", "rss_kb": 1234567, "rss_gb": 1.23, "aviso_3gb": true}
  {"evento": "fim", "passo": "nome_passo", "duracao_s": 123.45, "saida": 0}

Uso:
  python3 ferramentas/telemetria_weidu.py iniciar NOME_PASSO PID
  python3 ferramentas/telemetria_weidu.py pico NOME_PASSO
  python3 ferramentas/telemetria_weidu.py fim NOME_PASSO SAIDA

Para uso com subprocess, usar como context manager:
  with Telemetria("nome_passo", log_path) as tela:
      cod = subprocess.run([...], env={**os.environ, "MEMORY_LOG": tela.log_path})
"""
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, Iterator

LOG_DEFAULT = Path.home() / "Jogos/EET/telemetria-weidu.jsonl"
AVISO_LIMITE_GB = 3.0  # Avisar quando RSS passar de 3 GB


@dataclass
class EventoTelemetria:
    """Um evento de telemetria gravado em JSONL."""
    passo: str
    evento: str
    timestamp: str
    dados: Dict[str, Any] = field(default_factory=dict)
    
    def to_json(self) -> str:
        d = {
            "passo": self.passo,
            "evento": self.evento,
            "timestamp": self.timestamp,
            **self.dados
        }
        return json.dumps(d, ensure_ascii=False)


class TelemetriaWeidu:
    """Gerencia a telemetria de memória e tempo de execução."""
    
    def __init__(self, log_path: Path = LOG_DEFAULT):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._arquivo = None
        
    def _abrir(self):
        if self._arquivo is None:
            self._arquivo = open(self.log_path, "a", encoding="utf-8")
            
    def registrar(self, evento: str, passo: str, **dados):
        """Registra um evento na telemetria."""
        self._abrir()
        e = EventoTelemetria(
            passo=passo,
            evento=evento,
            timestamp=datetime.now().isoformat(),
            dados=dados
        )
        self._arquivo.write(e.to_json() + "\n")
        self._arquivo.flush()
        
    def fechar(self):
        if self._arquivo is not None:
            self._arquivo.close()
            self._arquivo = None
            
    def __enter__(self):
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.fechar()
        return False


@contextmanager
def telemetria_processo(passo: str, log_path: Path = LOG_DEFAULT) -> Iterator[TelemetriaWeidu]:
    """Context manager que monitora memória e tempo de um processo Weidu.
    
    Uso:
      with telemetria_processo("etapa-1") as tela:
          cod = subprocess.run([...], env={**os.environ, "MEMORY_LOG": str(tela.log_path)})
    """
    tela = TelemetriaWeidu(log_path)
    inicio = time.time()
    tela.registrar("inicio", passo, pid=os.getpid())
    
    try:
        yield tela
    finally:
        duracao = time.time() - inicio
        tela.registrar("fim", passo, duracao_s=round(duracao, 2))
        tela.fechar()


def obter_memoria_pid(pid: int) -> Dict[str, int]:
    """Obtém RSS, anon-rss, file-rss do processo via /proc/[pid]/status."""
    status_path = f"/proc/{pid}/status"
    rss_kb = anon_kb = file_kb = 0
    try:
        with open(status_path, "r") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    rss_kb = int(line.split()[1])
                elif line.startswith("RssAnon:"):
                    anon_kb = int(line.split()[1])
                elif line.startswith("RssFile:"):
                    file_kb = int(line.split()[1])
    except (FileNotFoundError, ValueError):
        pass
    return {"rss_kb": rss_kb, "anon_kb": anon_kb, "file_kb": file_kb}


def verificar_pico_memoria(passo: str, pid: Optional[int] = None) -> Dict[str, Any]:
    """Verifica o pico de memória de um processo ou todo o cgroup memory.usage_in_bytes."""
    if pid is None:
        # Tentar ler do cgroup (limitado a 4 GB pela política do systemd)
        try:
            with open("/sys/fs/cgroup/memory/memory.usage_in_bytes", "r") as f:
                uso_bytes = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            # Fallback para ps
            try:
                result = subprocess.run(["ps", "-o", "rss=", "-p", str(os.getpid())], 
                                        capture_output=True, text=True)
                uso_bytes = int(result.stdout.strip()) * 1024
            except:
                return {"rss_kb": 0, "rss_gb": 0.0}
    else:
        mem = obter_memoria_pid(pid)
        uso_bytes = mem["rss_kb"] * 1024
        
    rss_gb = uso_bytes / (1024 * 1024 * 1024)
    rss_kb = uso_bytes // 1024
    
    aviso = rss_gb >= AVISO_LIMITE_GB
    
    return {
        "rss_kb": rss_kb,
        "rss_gb": round(rss_gb, 3),
        "aviso_3gb": aviso,
        "pid": pid or os.getpid()
    }


def linha_de_comando(passo: str) -> str:
    """Retorna o comando para usar como linha de comando.
    
    Para scripts existentes, modifica para usar streaming em vez de lista em memória.
    Exemplo de uso:
      python3 ferramentas/telemetria_weidu.py iniciar refazer-eet $$
    """
    return f"python3 {__file__} iniciar {passo} $$"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    
    # Subcommand iniciar
    m = sub.add_parser("iniciar", help="Registra início de etapa")
    m.add_argument("passo", help="Nome da etapa/passo")
    m.add_argument("--log", type=Path, default=LOG_DEFAULT, help="Arquivo de log JSONL")
    
    # Subcommand pico
    p = sub.add_parser("pico", help="Verifica pico de memória")
    p.add_argument("passo", help="Nome da etapa/passo")
    p.add_argument("--pid", type=int, default=None, help="PID do processo (default: atual)")
    p.add_argument("--log", type=Path, default=LOG_DEFAULT, help="Arquivo de log JSONL")
    
    # Subcommand fim
    f = sub.add_parser("fim", help="Registra fim de etapa")
    f.add_argument("passo", help="Nome da etapa/passo")
    f.add_argument("saida", type=int, help="Código de saída do processo")
    f.add_argument("--duracao", type=float, default=None, help="Duração em segundos (computa se não fornecido)")
    f.add_argument("--log", type=Path, default=LOG_DEFAULT, help="Arquivo de log JSONL")
    
    # Subcommand status
    s = sub.add_parser("status", help="Mostra status atual")
    
    args = ap.parse_args(argv)
    tela = TelemetriaWeidu(args.log if hasattr(args, 'log') else LOG_DEFAULT)
    
    if args.cmd == "iniciar":
        tela.registrar("inicio", args.passo, pid=os.getpid())
        tela.fechar()
        print(f"Iniciado {args.passo} (PID {os.getpid()})")
        
    elif args.cmd == "pico":
        info = verificar_pico_memoria(args.passo, args.pid)
        tela.registrar("pico_memoria", args.passo, **info)
        tela.fechar()
        print(f"Pico memória: {info['rss_gb']:.3f} GB ({info['rss_kb']} KB)")
        if info["aviso_3gb"]:
            print(f"AVISO: Memória >= {AVISO_LIMITE_GB} GB - risco de OOM!")
            
    elif args.cmd == "fim":
        duracao = args.duracao if args.duracao else 0.0
        tela.registrar("fim", args.passo, saida=args.saida, duracao_s=duracao)
        tela.fechar()
        print(f"Finalizado {args.passo}: saída {args.saida}, duração {duracao:.2f}s")
        
    elif args.cmd == "status":
        info = verificar_pico_memoria("status_atual")
        print(f"Memória atual: {info['rss_gb']:.3f} GB")
        if info["aviso_3gb"]:
            print(f"AVISO: Memória >= {AVISO_LIMITE_GB} GB - risco de OOM!")
        # Mostrar últimos eventos
        if tela.log_path.exists():
            with open(tela.log_path, "r") as f:
                linhas = f.readlines()[-10:]
                for linha in linhas:
                    print("  " + linha.strip())
                    
    return 0


if __name__ == "__main__":
    sys.exit(main())