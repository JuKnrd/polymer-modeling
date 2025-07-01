#!/bin/bash -l
#SBATCH --ntasks 16
#SBATCH --partition=p2GPU40
#SBATCH --time 72:00:00
#SBATCH --job-name=epoxy_cnt_nh2
#SBATCH --exclusive

# srun --partition=p2GPU40 --exclusive --ntasks 16 --wait=0 --pty bash -i

SCRATCH=/gpfs/scratch/konradj
WORK=/gpfs/work/konradj
MYWORKDIR=$WORK/$SLURM_JOBID
mkdir $MYWORKDIR

cp -r $SLURM_SUBMIT_DIR/* $MYWORKDIR
cd $MYWORKDIR

module purge
module load compilers/cuda/12.2
module load compilers/gnu/11.1.1
module load applications/python/3.9
module load applications/utils/cmake3.25.2
module load compilers/intel/2020.1.217


export lammps=/gpfs/home/konradj/programs/lammps-2Aug2023/build/lmp_A100
export ng=2
export np=8


mpirun -np $np $lammps -in in.genbox_epoxy -pk gpu $ng neigh no -sf gpu

mpirun -np $np $lammps -in in.merge -pk gpu $ng neigh no -sf gpu

mpirun -np $np $lammps -in in.equilibrate -pk gpu $ng neigh no -sf gpu

mpirun -np $np $lammps -in in.relax -pk gpu $ng neigh no -sf gpu

mpirun -np $np $lammps -in in.bond -pk gpu $ng neigh no -sf gpu

mpirun -np $np $lammps -in in.relax_cl -pk gpu $ng neigh no -sf gpu


cp -r * $SLURM_SUBMIT_DIR

rm -rf $MYWORKDIR

sleep 5

exit






