########################################################################################################################
# Description
########################################################################################################################
# By default, VUnit runs all simulations of a thread in one single Modelsim/Questa process. For runs with several
# thousand simulations this process may crash because resources seem to leak inside the simulator. This file allows
# restarting the simulator process after a given number of simulations.
#
# Note: Test cases of testbenches using "run_all_in_same_sim" are executed in one simulation and count only once.
#
# VUnit does not provide this feature (only "--unique-sim", which restarts the simulator for every simulation). Hence
# private VUnit methods are patched. Written against VUnit 4.7.1 and 5.0.0.dev16.

########################################################################################################################
# Imports
########################################################################################################################
import argparse
import threading

########################################################################################################################
# Functions
########################################################################################################################

def chunk_size(value):
    """
    Argparse type for the chunk size (integer >= 1)
    """
    try:
        size = int(value)
    except ValueError:
        size = 0
    if size < 1:
        raise argparse.ArgumentTypeError(f"chunk size must be an integer >= 1, got '{value}'")
    return size

def enable(size):
    """
    Restart the simulator process after every "size" simulations. Simulations are counted per VUnit thread because
    every thread uses its own simulator process.

    :param size: Number of simulations to execute before the simulator process is restarted
    """
    from vunit.sim_if.vsim_simulator_mixin import VsimSimulatorMixin

    state = threading.local()
    run_persistent = VsimSimulatorMixin._run_persistent

    def run_and_restart(self, *args, **kwargs):
        try:
            return run_persistent(self, *args, **kwargs)
        finally:
            state.count = getattr(state, "count", 0) + 1
            if state.count >= size:
                state.count = 0
                # VUnit automatically starts a new process if none is registered for the thread
                shell = self._persistent_shell
                with shell._lock:
                    process = shell._processes.pop(threading.current_thread().ident, None)
                # Quit cleanly and wait, so that all files (e.g. coverage) are written
                if process is not None and process.is_alive():
                    process.writeline("quit -force -code 0")
                    process.wait()

    VsimSimulatorMixin._run_persistent = run_and_restart
