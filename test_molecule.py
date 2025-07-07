from ase.io.lammpsdata import read_lammps_data

from ase.visualize import view
from ase.io.lammpsrun import read_lammps_dump_text

import nglview as nv

import numpy as np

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


datafile = 'data.molecule'

atoms = read_lammps_data(datafile, atom_style='full')
atoms.new_array('connectivity', bond_array)

bond_array = extract_bonds_from_lammps_datafile(datafile)
atoms.new_array('bonds', bond_array, dtype=object)

view_atoms = nv.show_ase(atoms)
view_atoms.add_ball_and_stick(color_scheme='element')
view_atoms

trajectory_file = 'molecule.lammpstrj'
with open(trajectory_file, 'r') as f:
    traj = read_lammps_dump_text(f, index = slice(None))

for frame in traj:
    frame.new_array('bonds', bond_array.copy(), dtype=object)

view_traj = nv.show_asetraj(traj)
view_traj.add_ball_and_stick(color_scheme='element')

