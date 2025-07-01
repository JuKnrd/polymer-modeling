import subprocess
import os
import shlex
import select

def run_lammps(input_file):
    lammps_exec = os.environ['LAMMPS_COMMAND']
    cmd = shlex.split(lammps_exec)
    cmd.extend(["-in", input_file])

    try:
        # Start the subprocess with unbuffered output
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, universal_newlines=True)

        # Function to read output in a non-blocking way
        def read_output(stream, name):
            for line in iter(stream.readline, ''):
                if line:
                    print(f"{line.strip()}")
            stream.close()

        # Start threads for reading stdout and stderr
        stdout_thread = threading.Thread(target=read_output, args=(process.stdout, ''))
        stderr_thread = threading.Thread(target=read_output, args=(process.stderr, ''))

        stdout_thread.start()
        stderr_thread.start()

        # Wait for completion of the subprocess
        process.wait()

        # Wait for threads to complete
        stdout_thread.join()
        stderr_thread.join()

        return process.returncode

    except subprocess.CalledProcessError as e:
        print(f"An error occurred while running LAMMPS: {e}")

from rdkit import Chem
from rdkit.Chem import AllChem
from ase import Atoms
from ase.io import read, write

def smi2ase(smiles_string):
    mol = Chem.MolFromSmiles(smiles_string)
    mol = Chem.AddHs(mol)
    AllChem.EmbedMolecule(mol)
    conformer = mol.GetConformer()
    
    symbols = [atom.GetSymbol() for atom in mol.GetAtoms()]
    positions = conformer.GetPositions()

    atoms = Atoms(symbols=symbols, positions=positions)
    return atoms


