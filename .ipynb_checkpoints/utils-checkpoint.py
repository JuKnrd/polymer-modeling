def run_lammps(input_file):
    import subprocess
    import os
    import shlex
    import select
    import threading

    try:
        module_load = subprocess.Popen('module load lammps/20240829; which mpirun; which lmp', shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = module_load.communicate()

        if module_load.returncode != 0:
            print(f"Error loading LAMMPS module or finding executables: {stderr.decode()}")
            return None

        paths = stdout.decode().strip().splitlines()
        mpirun_exec = paths[0]
        lammps_exec = paths[1]

        if not mpirun_exec or not lammps_exec:
            print("Error: 'mpirun' or 'lmp' not found.")
            return None

    except Exception as e:
        print(f"Error loading LAMMPS module: {e}")
        return None

    num_tasks = os.getenv("SLURM_NTASKS", "1") 
    
    cmd = [mpirun_exec, "-np", num_tasks, lammps_exec, "-in", input_file]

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

    from MDAnalysis.coordinates import XYZ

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

    if filetype == "data":
        with mda.Writer(outfile) as w:
            w.write(u.atoms)
    elif filetype == "trj":
        with XYZ.XYZWriter(outfile, n_atoms=len(u.atoms)) as w:
            for ts in u.trajectory:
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
    

