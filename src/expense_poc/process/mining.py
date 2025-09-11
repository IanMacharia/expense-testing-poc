from pm4py.objects.log.importer.xes import importer as xes_importer
from pm4py.algo.discovery.dfg import algorithm as dfg_discovery
from pm4py.statistics.traces.generic.log import case_statistics

def discover_dfg(xes_path):
  log = xes_importer.apply(xes_path)
  dfg = dfg_discovery.apply(log)  # directly-follows graph
  cycle_times = case_statistics.get_all_cyclerelated_case_durations(log)
  return dfg, cycle_times
