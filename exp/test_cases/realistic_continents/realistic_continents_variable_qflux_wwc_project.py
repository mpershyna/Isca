import os

import numpy as np

import f90nml

from isca import IscaCodeBase, DiagTable, Experiment, Namelist, GFDL_BASE

NCORES = 4
base_dir = os.path.dirname(os.path.realpath(__file__))
# a CodeBase can be a directory on the computer,
# useful for iterative development
cb = IscaCodeBase.from_directory(GFDL_BASE)

# or it can point to a specific git repo and commit id.
# This method should ensure future, independent, reproducibility of results.
# cb = DryCodeBase.from_repo(repo='https://github.com/isca/isca', commit='isca1.1')

# compilation depends on computer specific settings.  The $GFDL_ENV
# environment variable is used to determine which `$GFDL_BASE/src/extra/env` file
# is used to load the correct compilers.  The env file is always loaded from
# $GFDL_BASE and not the checked out git repo.

# create an Experiment object to handle the configuration of model parameters
# and output diagnostics
exp = Experiment('WWC_control_co2600', codebase=cb)

#Add any input files that are necessary for a particular experiment.
exp.inputfiles = [os.path.join(GFDL_BASE,'input/land_masks/era_land_t42.nc'),os.path.join(GFDL_BASE,'input/rrtm_input_files/ozone_1990.nc'),
                      os.path.join(base_dir,'input/ami_qflux_ctrl_ice_4320.nc'), os.path.join(base_dir,'input/siconc_clim_amip.nc')]

#Tell model how to write diagnostics
diag = DiagTable()
diag.add_file('atmos_monthly', 30, 'days', time_units='days')
diag.add_file('atmos_daily', 1, 'days', time_units='days')
diag.add_file('atmos_6_hourly', 6, 'hours', time_units='hours')

#Tell model which diagnostics to write
diag.add_field('dynamics', 'ps', time_avg=True)
diag.add_field('dynamics', 'bk')
diag.add_field('dynamics', 'pk')
diag.add_field('dynamics', 'zsurf') #need at least ps, pk, bk and zsurf to do vertical interpolation onto plevels from sigma
diag.add_field('atmosphere', 'precipitation', time_avg=True)
diag.add_field('mixed_layer', 't_surf', time_avg=True)
diag.add_field('dynamics', 'sphum', time_avg=True)
diag.add_field('dynamics', 'ucomp', time_avg=True)
diag.add_field('dynamics', 'vcomp', time_avg=True)
diag.add_field('dynamics', 'temp', time_avg=True)
diag.add_field('dynamics', 'vor', time_avg=True)
diag.add_field('dynamics', 'div', time_avg=True)
diag.add_field('atmosphere', 'rh', time_avg=True)
diag.add_field('atmosphere', 'sphum_2m', time_avg=True)
diag.add_field('atmosphere', 'rh_2m', time_avg=True)
diag.add_field('atmosphere', 'temp_2m', time_avg=True)
diag.add_field('mixed_layer', 'flux_lhe', time_avg=True)
diag.add_field('atmosphere', 'bucket_depth', time_avg=True)
diag.add_field('atmosphere', 'bucket_depth_conv', time_avg=True)
diag.add_field('atmosphere', 'bucket_depth_cond', time_avg=True)
diag.add_field('atmosphere', 'bucket_depth_lh', time_avg=True)
diag.add_field('rrtm_radiation', 'flux_sw', time_avg=True)
diag.add_field('rrtm_radiation', 'flux_lw', time_avg=True)
diag.add_field('rrtm_radiation', 'toa_sw', time_avg = True)
diag.add_field('rrtm_radiation', 'rrtm_albedo', time_avg = True)
diag.add_field('rrtm_radiation', 'co2', time_avg = True)
diag.add_field('mixed_layer', 'ml_heat_cap', time_avg = True)
diag.add_field('rrtm_radiation', 'olr', time_avg = True)
diag.add_field('mixed_layer', 'flux_t', time_avg = True)
diag.add_field('dynamics', 'omega', time_avg = True)
diag.add_field('dynamics', 'slp', time_avg = True)
diag.add_field('dynamics', 'height', time_avg = True)
diag.add_field('vert_turb', 'z_pbl', time_avg = True)

exp.diag_table = diag


#Empty the run directory ready to run
exp.clear_rundir()

#Define values for the 'core' namelist
namelist_name = os.path.join(GFDL_BASE, 'exp/test_cases/realistic_continents/namelist_basefile_wwc_project.nml')
nml = f90nml.read(namelist_name)
exp.namelist = nml

exp.update_namelist({
    'mixed_layer_nml': {
        'do_qflux' : False, #Don't use analytic formula for q-fluxes 
        'load_qflux' : True, #Do load q-flux field from an input file
        'time_varying_qflux' : True, #q-flux will be time-varying
        'qflux_file_name' : 'ami_qflux_ctrl_ice_4320', #Name of q-flux input file
    }
})


#Lets do a run!
if __name__=="__main__":
    cb.compile()  # compile the source code to working directory $GFDL_WORK/codebase

    exp.run(1, use_restart=False, num_cores=NCORES)
    #for i in range(2,121):
    #    exp.run(i, num_cores=NCORES)
