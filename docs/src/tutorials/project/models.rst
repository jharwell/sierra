..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/models:

================================
Compare Results Against a Model
================================

If you have an equation which predicts your results, SIERRA can draw it on the same
graph as the results themselves. This tutorial adds two models to the project from
:ref:`tutorials/project/first-project`. For all options, see
:ref:`plugins/proc/modelrunner`.

There are two kinds of models:

- *Intra-experiment* models predict something over time in one experiment, and are
  drawn on ``stacked_line`` graphs in the ``intra-exp`` section.

- *Inter-experiment* models predict one number for each experiment, and are drawn
  on ``summary_line`` graphs.

The Math
========

A filter only changes the amplitude and phase of a sine wave. How much is given by
its frequency response :math:`H`, which is easy to calculate for our filters. If
the sensor noise has a standard deviation of :math:`\sigma`, and the filter scales
the variance of the noise by :math:`g`, then the RMS error for a sine wave with an
amplitude of 1 should be:

.. math::

   \sqrt{g \sigma^2 + \frac{|1 - H|^2}{2}}

The first part is noise which gets through the filter, and the second is the
filter lagging behind the signal.

Step 1: Create a Model Plugin
=============================

Models are plugins too, so they need a ``.sierraplugin`` file. This plugin contains
two models, both in ``response.py``:

.. code-block:: bash

   mkdir models
   touch models/.sierraplugin

.. code-block:: python
   :caption: models/__init__.py

   def sierra_plugin_type() -> str:
       return "model"


   def sierra_models(model_type: str) -> list[str]:
       return ["response.Output"] if model_type == "intra" else ["response.Error"]

Step 2: Write the Models
========================

Both models read the parameters they need from the input files generated in stage
1. This way they are always the ones which were actually used, whatever the batch
criteria, controller, and scenario:

.. code-block:: python
   :caption: models/response.py

   def _read_input(exp_input_root: pathlib.Path) -> dict:
       """Read the input file of the first run.

       The inputs of all runs in an experiment only differ in seed and output path.
       """
       fpath = next(exp_input_root.glob("*_run0.json"))
       return json.loads(fpath.read_text(encoding="utf-8"))


   def _omega(config: dict) -> float:
       """Calculate how far the signal's phase moves between datapoints."""
       setup = config["exp_setup"]
       dt = float(setup["length"]) / (int(setup["n_datapoints"]) - 1)
       return 2.0 * math.pi * float(config["signal"]["freq"]) * dt


   def _response(config: dict) -> complex:
       """Calculate the frequency response at the frequency of the signal."""
       z = cmath.exp(-1j * _omega(config))
       params = config["filter"]
       if params["type"] == "average":
           window = int(params["window"])
           return sum(z**k for k in range(window)) / window
       if params["type"] == "lowpass":
           gain = float(params["gain"])
           return gain / (1.0 - (1.0 - gain) * z)
       return 1.0 + 0.0j


   def _noise_gain(params: dict) -> float:
       """Calculate how much the filter scales the variance of the noise."""
       if params["type"] == "average":
           return 1.0 / int(params["window"])
       if params["type"] == "lowpass":
           gain = float(params["gain"])
           return gain / (2.0 - gain)
       return 1.0

The intra-experiment model returns a value for each row of the graph's data:

.. code-block:: python
   :caption: models/response.py

   class Output(IIntraExpModel1D):
       """Predicts the filter's output if the sensor had no noise."""

       def should_run(
           self, criteria: bc.XVarBatchCriteria, cmdopts: types.Cmdopts, exp_num: int
       ) -> bool:
           return True

       def run(
           self,
           criteria: bc.XVarBatchCriteria,
           exp_num: int,
           cmdopts: types.Cmdopts,
           pathset: exproot.PathSet,
       ) -> list[pl.DataFrame]:
           config = _read_input(pathset.input_root)
           phase = _omega(config) * np.arange(int(config["exp_setup"]["n_datapoints"]))
           output = np.imag(_response(config) * np.exp(1j * phase))
           return [pl.DataFrame({"model": output})]

       def __repr__(self) -> str:
           return "Output"

The inter-experiment model returns a value for each experiment, labeled with its
name:

.. code-block:: python
   :caption: models/response.py

   class Error(IInterExpModel1D):
       """Predicts the RMS error of the filter in each experiment."""

       def should_run(self, criteria: bc.XVarBatchCriteria, cmdopts: types.Cmdopts) -> bool:
           # Inter-experiment models can only be plotted for one batch criteria
           return criteria.cardinality() == 1

       def run(
           self,
           criteria: bc.XVarBatchCriteria,
           cmdopts: types.Cmdopts,
           pathset: batchroot.PathSet,
       ) -> list[pl.DataFrame]:
           exp_names = criteria.gen_exp_names()
           errors = [self._error(_read_input(pathset.input_root / e)) for e in exp_names]
           df = pl.DataFrame({"Experiment ID": exp_names, "model": errors})
           # One per target in models.yaml
           return [df, df]

       def _error(self, config: dict) -> float:
           sensors = config["sensors"]
           noise = (
               float(sensors["noise"]) ** 2
               + float(sensors["outlier_rate"]) * float(sensors["outlier_size"]) ** 2
           )
           # The error from the filter lagging behind the signal, which is 0 if the
           # signal is constant.
           is_moving = float(config["signal"]["freq"]) > 0.0
           lag = abs(1.0 - _response(config)) ** 2 / 2.0 if is_moving else 0.0
           return math.sqrt(_noise_gain(config["filter"]) * noise + lag)

       def __repr__(self) -> str:
           return "Error"

``should_run()`` is for models which are only valid for some experiments. The full
file, including imports, is in the :xref:`sample project <SIERRA_SAMPLE_PROJECT>`.

Step 3: Choose the Graphs
=========================

.. code-block:: yaml
   :caption: config/models.yaml

   # https://sierra.readthedocs.io/en/master/src/plugins/proc/modelrunner.html
   intra-exp:
     - name: response.Output
       targets: [tracking]
       legend: [Predicted]

   inter-exp:
     - name: response.Error
       targets: [final-error, error-over-time]
       legend: [Predicted, Predicted]

For intra-experiment models, ``targets`` are the ``src`` of graphs. For
inter-experiment models, they are the ``dest``. ``run()`` must return one dataframe
for each target, in the same order.

Step 4: Run It
==============

Models run in stage 3, but not by default, so add ``proc.modelrunner``:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --proc proc.statistics proc.collate proc.modelrunner \
     --pipeline 3 4

.. list-table::
   :widths: 50 50

   * - .. figure:: figures/graphs-tracking.png

          ``graphs/c1-exp2/SLN-tracking.png``. The model predicts the lag.

     - .. figure:: figures/graphs-final-error.png

          ``graphs/inter-exp/SM-final-error.png``. The prediction has the right
          shape, but is a bit high.

The filter starts out with the correct value, and takes a while to fall behind. The
model doesn't take that into account, so the simulated error is lower. A longer run,
such as ``--exp-setup=exp_setup.T500``, doesn't help here, because the simulator
always records 50 datapoints, unless you say how many to record per second; e.g.,
``exp_setup.T500.K1``.

Using Results in a Model
========================

If a model needs simulation results as input, don't use the averages from
``proc.statistics``: in general, the result of a calculation on an average isn't
the average of the results (see :ref:`arch/adr/0011`). Instead, have
:ref:`plugins/proc/collate` put the values from all runs into one file:

.. code-block:: yaml
   :caption: config/collate.yaml

   - file: tracking
     cols: [rms_error]

This creates ``statistics/inter-exp/<experiment>/tracking-rms_error.csv``, with one
column per run. Read it in your model's ``run()`` from
``pathset.stat_interexp_root``.
