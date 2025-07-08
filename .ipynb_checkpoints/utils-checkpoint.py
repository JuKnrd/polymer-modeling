
def run_lammps(input_file):
    import subprocess
    import os
    import shlex
    import select
    import threading

    lammps_exec = "lmp"
    cmd = shlex.split(lammps_exec)
    cmd.extend(["-in", input_file])

    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, universal_newlines=True)

        def read_output(stream, name):
            for line in iter(stream.readline, ''):
                if line:
                    print(f"{line.strip()}")
            stream.close()

        stdout_thread = threading.Thread(target=read_output, args=(process.stdout, ''))
        stderr_thread = threading.Thread(target=read_output, args=(process.stderr, ''))

        stdout_thread.start()
        stderr_thread.start()
        process.wait()

        stdout_thread.join()
        stderr_thread.join()

        return process.returncode

    except subprocess.CalledProcessError as e:
        print(f"An error occurred while running LAMMPS: {e}")



def smi2ase(smiles_string):
    from rdkit import Chem
    from rdkit.Chem import AllChem
    from ase import Atoms
    from ase.io import read, write
    
    mol = Chem.MolFromSmiles(smiles_string)
    mol = Chem.AddHs(mol)
    AllChem.EmbedMolecule(mol)
    conformer = mol.GetConformer()
    
    symbols = [atom.GetSymbol() for atom in mol.GetAtoms()]
    positions = conformer.GetPositions()

    atoms = Atoms(symbols=symbols, positions=positions)
    return atoms



def show_py3dmol(file, width=800, height=600):
    import os
    import MDAnalysis as mda
    from pathlib import Path

    basename = os.path.basename(file)

    if basename.startswith("data."):
        u = mda.Universe(file, format="DATA")
        name = basename.split("data.")[1]
        filetype = "data"
    elif basename.endswith(".lammpstrj"):
        u = mda.Universe(file, format="LAMMPSDUMP")
        name = basename.rsplit(".lammpstrj", 1)[0]
        filetype = "trj"
    else:
        print("Not a LAMMPS data file or lammpstrj")
        return

    directory = os.path.dirname(file)
    outfile = os.path.join(directory, f"{name}.xyz")

    type_map = {
        1: 'O',
        2: 'O',
        3: 'N',
        4: 'C',
        5: 'C',
        6: 'C',
        7: 'H',
        8: 'H',
        9: 'H',
        10: 'C',
        11: 'N',
        12: 'C',
        13: 'H'
    }
    
    types = u.atoms.types.astype(int)
    names = [type_map.get(t, 'X') for t in types]
    u.add_TopologyAttr('names', names)
    u.add_TopologyAttr('elements', names)
    
    with mda.Writer(outfile) as w:
        w.write(u.atoms)
    
    import py3Dmol

    with open(outfile) as f:
        xyz_data = f.read()
    
    view = py3Dmol.view(width=600, height=400)
    
    view.addModelsAsFrames(xyz_data, 'xyz')
    view.setStyle({'stick': {}})
    view.zoomTo()
    
    view.animate({'loop': 'forward', 'interval': 100})
    view.show()
    

