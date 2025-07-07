import subprocess
import os
import shlex
import select
import threading

def run_lammps(input_file):
    lammps_exec = "lmp"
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

def extract_bonds_from_lammps_datafile(filepath):
    bonds = []
    in_bonds = False
    with open(filepath, 'r') as f:
        for line in f:
            if 'Bonds' in line:
                in_bonds = True
                continue
            if in_bonds:
                if line.strip() == '':
                    break  # End of Bonds section
                parts = line.strip().split()
                if len(parts) == 4:
                    # Format: id, type, atom1, atom2
                    atom1 = int(parts[2]) - 1  # convert to 0-based
                    atom2 = int(parts[3]) - 1
                    bonds.append([atom1, atom2])
    return np.array(bonds)


import py3Dmol
import numpy as np
from ase.neighborlist import NeighborList, natural_cutoffs

def show_ase_py3dmol(atoms, radius=0.3, bond_radius=0.1, width=800, height=600):
    """
    Visualize an ASE atoms object using py3Dmol with bonding based on NeighborList.

    Parameters:
    -----------
    atoms : ase.Atoms
        ASE atoms object to visualize
    radius : float
        Radius of atoms in the visualization
    bond_radius : float
        Radius of bonds (cylinders)
    width : int
        Width of the viewer
    height : int
        Height of the viewer

    Returns:
    --------
    py3Dmol.view
        The viewer object (already displayed in Jupyter)
    """

    # Center the atoms around the origin
    positions = atoms.get_positions()
    atoms.set_positions(positions - atoms.get_center_of_mass())

    # Create neighbor list for bonding
    cutoffs = natural_cutoffs(atoms, mult=1.25)
    nl = NeighborList(cutoffs, skin=0.0, self_interaction=False, bothways=True)
    nl.update(atoms)

    # Collect atoms and bonds
    atom_lines = []
    bond_lines = []

    for i, atom in enumerate(atoms):
        x, y, z = atom.position
        atom_lines.append((atom.symbol, float(x), float(y), float(z)))

        neighbors, _ = nl.get_neighbors(i)
        for j in neighbors:
            if i < j:
                bond_lines.append((i, j))

    # Build 3Dmol viewer
    view = py3Dmol.view(width=width, height=height)

    for i, (elem, x, y, z) in enumerate(atom_lines):
        color = (
            "gray" if elem == "C" else
            "red" if elem == "O" else
            "blue" if elem == "N" else
            "white"
        )
        view.addSphere({
            "center": {"x": x, "y": y, "z": z},
            "radius": radius,
            "color": color,
            "tooltip": f"{elem} {i}"
        })

    for i, j in bond_lines:
        x1, y1, z1 = atoms[i].position
        x2, y2, z2 = atoms[j].position
        dist = np.linalg.norm([x1 - x2, y1 - y2, z1 - z2])
    
        if dist <= 2.5:
            view.addCylinder({
                "start": {"x": x1, "y": y1, "z": z1},
                "end": {"x": x2, "y": y2, "z": z2},
                "radius": bond_radius,
                "color": "gray"
            })

    view.zoomTo()
    view.show()

    return view

