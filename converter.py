import sys

# Periodic table (approximate atomic weights)
element_masses = {
    'H': 1.008, 'He': 4.003, 'Li': 6.94, 'Be': 9.012, 'B': 10.81,
    'C': 12.01, 'N': 14.01, 'O': 16.00, 'F': 18.998, 'Ne': 20.18,
    'Na': 22.99, 'Mg': 24.305, 'Al': 26.98, 'Si': 28.085, 'P': 30.97,
    'S': 32.06, 'Cl': 35.45, 'K': 39.098, 'Ar': 39.95, 'Ca': 40.08,
    'Fe': 55.85, 'Cu': 63.55, 'Zn': 65.38, 'Br': 79.90, 'I': 126.9
}

def guess_element(mass, tol=0.5):
    closest = 'X'
    diff = float('inf')
    for element, ref_mass in element_masses.items():
        d = abs(mass - ref_mass)
        if d < diff and d <= tol:
            closest = element
            diff = d
    return closest

def read_lammps_data(filename):

    molff = {}
    property = {}
    section = ""
    xlo = ylo = zlo = xhi = yhi = zhi = 0.0

    datafile = open(f'{filename}', "r")
    datafile.readline()
    for line in datafile:
        data = line.split()
        if len(data) == 0 or line[0] == '#':
            continue
        if data[0] in ["Masses", "Pair", "Bond", "Angle", "Dihedral", "Improper", "Atoms", "Velocities", "Bonds", "Angles", "Dihedrals", "Impropers"]:
            section = data[0]
            molff[section] = []
            continue
        if data[1] in ["atoms", "bonds", "angles", "dihedrals", "impropers", "atom", "bond", "angle", "dihedral"]:
            property[data[1]] = data[0]
            continue
        if section != "":
            molff[section].append(line)

        if len(data) > 3:
            if data[2] == "xlo":
                xlo = float(data[0])
                xhi = float(data[1])
                continue
            if data[2] == "ylo":
                ylo = float(data[0])
                yhi = float(data[1])
                continue
            if data[2] == "zlo":
                zlo = float(data[0])
                zhi = float(data[1])  
                continue  
        else:
            continue
    datafile.close()

    pbc = [[xlo, xhi], [ylo, yhi], [zlo, zhi]]

    # Build atom and bond data
    masses = {}
    atoms = {}
    bonds = []

    print(molff)

    for line in molff.get("Masses", []):
        parts = line.split()
        atom_type = int(parts[0])
        mass = float(parts[1])
        masses[atom_type] = guess_element(mass)

    for line in molff.get("Atoms", []):
        parts = line.split()
        atom_id = int(parts[0])
        atom_type = int(parts[2])
        x, y, z = map(float, parts[4:7])
        element = masses.get(atom_type, 'X')
        atoms[atom_id] = (element, x, y, z)

    for line in molff.get("Bonds", []):
        parts = line.split()
        atom1 = int(parts[2])
        atom2 = int(parts[3])
        bonds.append((atom1, atom2))

    return atoms, bonds, pbc

def write_pdb(atoms, bonds, output_file):
    with open(output_file, 'w') as f:
        for atom_id in sorted(atoms.keys()):
            element, x, y, z = atoms[atom_id]
            f.write(f"HETATM{atom_id:5d} {element:>2s}   MOL     1    {x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           {element:>2s}\n")
        for atom1, atom2 in bonds:
            f.write(f"CONECT{atom1:5d}{atom2:5d}\n")
        f.write("END\n")

def convert_lammps_to_pdb(input_file, output_file):
    atoms, bonds, pbc = read_lammps_data(input_file)
    print(bonds)
    write_pdb(atoms, bonds, output_file)
    print(f"Converted '{input_file}' to '{output_file}' with {len(atoms)} atoms and {len(bonds)} bonds.")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python converter.py input.data output.pdb")
        sys.exit(1)
    convert_lammps_to_pdb(sys.argv[1], sys.argv[2])
