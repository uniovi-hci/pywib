Eye tracking
------------

PyWIB can be used to calculate descriptive movement values from eye-tracking
data. The following example models data collected with a **Tobii Pro Spectrum**
using the Tobii Pro SDK. It uses synthetic samples, not a Tobii Pro Lab export.

Tobiis SDK's ``system_time_stamp`` is in microseconds on the recording computer's
clock, with an arbitrary origin; it is not a Unix timestamp or a raw QPC tick
count. If you wish to work with Unix time, record a reference pair consisting of the SDK's
``tobii_research.get_system_time_stamp()`` and a Unix time from
``time.time_ns()`` as close together as possible on the recording computer,
while recording. Save the pair with the data. The example uses a synthetic
reference pair in microseconds; replace it with the pair from your recording.
This is **not necessary** for PyWIB, but a common practice when working with this library is using Unix timestamps.
See Tobii's `time stamp documentation
<https://developer.tobiipro.com/commonconcepts/timestamp-and-timing.html>`_.

Next is an example on how to work with an eye-tracking dataset. The process consists on:
1. Converting to Unix timestamps (*Optional*)
2. Updating the events to be of type gaze
3. Renaming the columns using PyWIBS to_pywib_df methods
4. Applying PyWIBs metrics on the DataFrame

.. code-block:: python

   import pandas as pd
   from pywib import ColumnNames, EventTypes, to_pywib_df, velocity

   # Synthetic SDK system timestamps and gaze positions in screen pixels.
   df = pd.DataFrame({
       "Participant": ["s1"] * 3,
       "Gaze Point X": [100.0, 110.0, 120.0],
       "Gaze Point Y": [200.0, 205.0, 210.0],
       "system_time_stamp": [10_000_000, 10_010_000, 10_020_000],
   })
   
   #1. Convert the eye-tracker timestamps to UNIX timestamps
   reference_system_us = 10_000_000
   reference_unix_us = 1_700_000_000_000_000
   df["unix_ms"] = (
       reference_unix_us + df["system_time_stamp"] - reference_system_us
   ) / 1000
   
   #2. Update all events to be of type gaze, for PyWIB to recognise them
   df["Event"] = EventTypes.EVENT_GAZE
   #3. Rename columns and apply PyWIBs methods
   df = to_pywib_df(
       df=df,
       colSessionId="Participant",
       colX="Gaze Point X",
       colY="Gaze Point Y",
       colTimeStamp="unix_ms",
       colEventType="Event",
   )
   traces = velocity(df=df, per_traces=True)
   print(traces["s1"][0][[ColumnNames.TIME_STAMP, ColumnNames.VELOCITY]])


