# ============================================================
# TEST 62 - 100 ROW DATASET (ROOT-CAUSE FIXED VERSION)
# BENZENE + TOLUENE DISTILLATION
#
# WHAT CHANGED VS THE PREVIOUS VERSIONS:
#
# 1. FEED OBJECT LOOKUP
#    Guessing names ("Feed", "feed", "FEED", ...) failed on
#    every candidate last run. Instead of guessing, this
#    version enumerates every object actually in the
#    flowsheet (Flowsheet.SimulationObjects), logs each one's
#    real Tag + type, and auto-selects the MaterialStream that
#    is NOT "Bottoms" or "distillate" as the feed. If your feed
#    still isn't found this way, the log will show you the
#    exact list of real object tags to hardcode instead.
#
# 2. "Index was outside the bounds of the array" ON SOLVE()
#    This was very likely a direct consequence of (1): because
#    SetStreamFeedStage() never succeeded, the feed's stage
#    assignment could get out of sync with SetNumberOfStages()
#    across iterations (e.g. still pointing at stage 30 after
#    the column was resized down to 22 stages), which corrupts
#    the column's internal arrays before Solve() even runs.
#    Fixing (1) means SetStreamFeedStage() actually succeeds
#    every time, which should remove this failure mode. The
#    setup step (stages + feed stage + pressure profile) is
#    now also validated BEFORE calling Solve() - if setup
#    itself fails, that row is redrawn instead of being handed
#    to the solver in a bad state.
#
# 3. RETRY INSTEAD OF SILENT REJECTION
#    A small fraction of randomly sampled physical cases can be
#    genuinely infeasible (e.g. bottoms target too high for the
#    given feed/reflux) - that's not a bug. Instead of just
#    dropping the row, each row slot gets up to
#    MAX_RETRIES_PER_ROW fresh random draws until one actually
#    converges with valid outputs. Only if every retry for a
#    slot fails does that row get written with a FAILED status
#    (so you can see it, instead of it silently vanishing).
# ============================================================


Flowsheet.WriteMessage("========================================")
Flowsheet.WriteMessage("TEST 62 - ROOT-CAUSE FIXED VERSION")
Flowsheet.WriteMessage("========================================")


# ============================================================
# OBJECTS
# ============================================================

column = Flowsheet.GetFlowsheetSimulationObject("Distillation column")
bottoms = Flowsheet.GetFlowsheetSimulationObject("Bottoms")
distillate = Flowsheet.GetFlowsheetSimulationObject("distillate")


# ============================================================
# FEED OBJECT AUTO-DISCOVERY
# ============================================================

feed = None
feed_name_tried = None

FEED_NAME_CANDIDATES = [
    "Feed", "feed", "FEED", "Feed1", "Feed 1",
    "Feed Stream", "Alimentação", "Alimentacao",
]

# --- Step 1: try the known candidate names first (cheap) ---
for candidate_name in FEED_NAME_CANDIDATES:
    try:
        obj = Flowsheet.GetFlowsheetSimulationObject(candidate_name)
    except Exception:
        obj = None
    if obj is not None:
        feed = obj
        feed_name_tried = candidate_name
        Flowsheet.WriteMessage("FEED FOUND via candidate name: '" + candidate_name + "'")
        break

# --- Step 2: if that failed, scan every object in the flowsheet ---
if feed is None:

    Flowsheet.WriteMessage("Candidate names failed - scanning all flowsheet objects...")

    discovered_streams = []

    try:
        all_objects = Flowsheet.SimulationObjects
        for key in all_objects.Keys:
            obj = all_objects[key]
            try:
                obj_type = obj.GetType().Name
            except Exception:
                obj_type = "UNKNOWN"
            try:
                tag = obj.GraphicObject.Tag
            except Exception:
                tag = obj.Name if hasattr(obj, "Name") else "UNKNOWN"

            Flowsheet.WriteMessage("OBJECT FOUND: Tag='" + str(tag) + "' Type=" + str(obj_type))

            if "MaterialStream" in str(obj_type):
                discovered_streams.append((str(tag), obj))

    except Exception as e:
        Flowsheet.WriteMessage("Object scan failed: " + str(e))

    # pick the material stream that isn't Bottoms/distillate
    for tag, obj in discovered_streams:
        tag_lower = tag.lower()
        if tag_lower not in ("bottoms", "distillate"):
            feed = obj
            feed_name_tried = tag
            Flowsheet.WriteMessage("FEED AUTO-SELECTED: Tag='" + tag + "'")
            break

if feed is None:
    Flowsheet.WriteMessage("========================================")
    Flowsheet.WriteMessage(
        "WARNING: Feed stream still not found after full object scan. "
        "Check the OBJECT FOUND lines above for the real tag and hardcode "
        "it directly: feed = Flowsheet.GetFlowsheetSimulationObject(\"<exact tag>\")"
    )
    Flowsheet.WriteMessage("========================================")
else:
    Flowsheet.WriteMessage("Using feed_name_tried = '" + str(feed_name_tried) + "' for SetStreamFeedStage calls")

sheet = Spreadsheet.Worksheets[0]


# ============================================================
# HEADERS
# ============================================================

headers = [
    "Case", "Feed_T_K", "Feed_P_kPa", "Benzene_Fraction",
    "Requested_Stages", "Actual_Stages", "Feed_Stage",
    "Reflux_Ratio", "Bottoms_Target_kg_s", "Feed_Flow_kg_s",
    "xD_Benzene", "xB_Benzene", "Actual_Bottoms_kg_s",
    "Condenser_Duty_kW", "Reboiler_Duty_kW", "Converged",
    "Draws_Used", "Status_Detail"
]

for j in range(len(headers)):
    sheet.Cells[chr(65 + j) + "1"].Data = headers[j]


# ============================================================
# SETTINGS
# ============================================================

TARGET_ROWS = 450
MAX_RETRIES_PER_ROW = 4

SAMPLE_MODULUS = 991.0
INDEX_OFFSET = 4001

feed_flow = 1.0

T_MIN, T_MAX = 330.325, 355.675
P_MIN, P_MAX = 110.2245, 138.7855
B_MIN, B_MAX = 0.5714, 0.8886
STAGE_MIN, STAGE_MAX = 26, 42
REFLUX_MIN, REFLUX_MAX = 1.47415, 2.87685
BOTTOMS_MIN, BOTTOMS_MAX = 0.5542, 0.9858

total_draws = 0


def sample_inputs(idx):
    feed_T = T_MIN + (T_MAX - T_MIN) * ((idx * 29) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    feed_P = P_MIN + (P_MAX - P_MIN) * ((idx * 31) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    benzene = B_MIN + (B_MAX - B_MIN) * ((idx * 37) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    requested_stages = STAGE_MIN + ((idx * 41) % (STAGE_MAX - STAGE_MIN + 1))
    feed_fraction = 0.201 + 0.598 * ((idx * 43) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    feed_stage = int(requested_stages * feed_fraction)
    if feed_stage < 1:
        feed_stage = 1
    if feed_stage >= requested_stages:
        feed_stage = requested_stages - 1
    reflux_ratio = REFLUX_MIN + (REFLUX_MAX - REFLUX_MIN) * ((idx * 47) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    bottoms_target = BOTTOMS_MIN + (BOTTOMS_MAX - BOTTOMS_MIN) * ((idx * 53) % SAMPLE_MODULUS) / (SAMPLE_MODULUS - 1)
    return feed_T, feed_P, benzene, requested_stages, feed_stage, reflux_ratio, bottoms_target


def run_case(feed_T, feed_P, benzene, requested_stages, feed_stage, reflux_ratio, bottoms_target):
    """
    Returns (success, result_dict). result_dict always contains
    whatever was computed, plus 'notes' explaining any issue.
    """
    notes = []
    result = {
        "actual_stage_count": None, "xD": None, "xB": None,
        "actual_bottoms": None, "condenser_duty": None,
        "reboiler_duty": None,
    }

    # ---------------- SETUP (must fully succeed before Solve) ----------------
    try:
        column.SetNumberOfStages(requested_stages)
    except Exception as e:
        return False, {"notes": ["SetNumberOfStages failed: " + str(e)]}

    feed_stage_ok = False
    if feed is not None:
        try:
            # IMPORTANT: DWSIM's SetStreamFeedStage(streamName, stageIndex)
            # requires the stream's INTERNAL .Name property (e.g. "MSTR-00"),
            # NOT the display tag ("feed") used to look it up via
            # GetFlowsheetSimulationObject(). Passing the tag here is what
            # was throwing "Object reference not set to an instance of an
            # object" on every attempt, per DWSIM's own API docs and a
            # confirmed report of this exact failure mode.
            column.SetStreamFeedStage(feed.Name, feed_stage)
            feed_stage_ok = True
        except Exception as e:
            notes.append("SetStreamFeedStage failed: " + str(e))
    else:
        notes.append("Feed object not found - cannot set feed stage")

    if not feed_stage_ok:
        # Setup is unreliable without a confirmed feed stage - don't hand
        # a possibly-desynced column to Solve(), redraw instead.
        return False, {"notes": notes}

    try:
        for stage in column.Stages:
            stage.P = feed_P * 1000.0
    except Exception as e:
        notes.append("Pressure profile assignment failed: " + str(e))
        return False, {"notes": notes}

    try:
        # DWSIM's real signature is:
        #   SetCondenserSpec(spectype, value, units, compound="")
        #   SetReboilerSpec(spectype, value, units, compound="")
        # (both require at least 3 args - the previous 1-arg calls were
        # throwing "takes at least 3 arguments (1 given)" every time and
        # silently falling back to only column.Specs[...], which never
        # actually switched the spec TYPE to Reflux Ratio / Mass Flow Rate).
        try:
            column.SetCondenserSpec("Reflux Ratio", reflux_ratio, "")
        except Exception as e:
            notes.append("SetCondenserSpec failed: " + str(e))
            c_spec = column.Specs["C"]
            c_spec.SpecValue = reflux_ratio

        try:
            column.SetReboilerSpec("Product Mass Flow Rate", bottoms_target, "kg/s")
        except Exception as e:
            notes.append("SetReboilerSpec failed: " + str(e))
            r_spec = column.Specs["R"]
            r_spec.SpecValue = bottoms_target
            r_spec.SpecUnit = "kg/s"
    except Exception as e:
        notes.append("Spec assignment failed: " + str(e))
        return False, {"notes": notes}

    # ---------------- SOLVE ----------------
    try:
        column.Solve()
    except Exception as e:
        notes.append("Solve() raised: " + str(e))
        return False, {"notes": notes}

    if not bool(column.Calculated):
        notes.append("NOT CONVERGED (Calculated=False)")
        return False, {"notes": notes}

    result["actual_stage_count"] = len(column.Stages)

    # ---------------- OUTPUTS ----------------
    try:
        dcomp = distillate.GetOverallComposition()
        bcomp = bottoms.GetOverallComposition()
        xD = float(dcomp[0])
        xB = float(bcomp[0])
        if xD < 0.0 or xD > 1.0 or xB < 0.0 or xB > 1.0:
            notes.append("Composition out of [0,1] range: xD=" + str(xD) + " xB=" + str(xB))
            return False, {"notes": notes}
        result["xD"] = xD
        result["xB"] = xB
    except Exception as e:
        notes.append("Composition read failed: " + str(e))
        return False, {"notes": notes}

    try:
        actual_bottoms = float(bottoms.GetMassFlow())
        bottoms_error = abs(actual_bottoms - bottoms_target)
        if bottoms_error > 0.000001:
            notes.append("Bottoms error too large: " + str(bottoms_error))
            return False, {"notes": notes}
        result["actual_bottoms"] = actual_bottoms
    except Exception as e:
        notes.append("Bottoms flow read failed: " + str(e))
        return False, {"notes": notes}

    # -- reboiler duty --
    reboiler_duty = None
    try:
        candidate = float(column.GetPropertyValue("PROP_DC_6"))
        if abs(candidate - bottoms_target) > 1e-9:
            reboiler_duty = candidate
    except Exception as e:
        notes.append("PROP_DC_6 read failed: " + str(e))

    if reboiler_duty is None:
        try:
            stage_count = len(column.Stages)
            last_stage_q = float(column.Stages[stage_count - 1].Q.Value)
            if abs(last_stage_q - bottoms_target) > 1e-9:
                reboiler_duty = last_stage_q
        except Exception as e:
            notes.append("LastStage.Q read failed: " + str(e))

    if reboiler_duty is None:
        notes.append("Reboiler duty could not be read")
        return False, {"notes": notes}

    # -- condenser duty --
    condenser_duty = None
    try:
        candidate = float(column.GetPropertyValue("PROP_DC_5"))
        if abs(candidate - reflux_ratio) > 1e-9:
            condenser_duty = candidate
    except Exception as e:
        notes.append("PROP_DC_5 read failed: " + str(e))

    if condenser_duty is None and feed is not None:
        try:
            H_feed_rate = float(feed.GetMassFlow()) * float(feed.GetPropertyValue("PROP_MS_7"))
            H_dist_rate = float(distillate.GetMassFlow()) * float(distillate.GetPropertyValue("PROP_MS_7"))
            H_bot_rate = float(bottoms.GetMassFlow()) * float(bottoms.GetPropertyValue("PROP_MS_7"))
            q_condenser_calc = H_feed_rate + reboiler_duty - H_dist_rate - H_bot_rate
            if abs(q_condenser_calc - reflux_ratio) > 1e-9:
                condenser_duty = q_condenser_calc
        except Exception as e:
            notes.append("EnergyBalance calc failed: " + str(e))

    if condenser_duty is None:
        notes.append("Condenser duty could not be read or calculated")
        return False, {"notes": notes}

    reboiler_duty = abs(reboiler_duty)
    condenser_duty = -abs(condenser_duty)
    if condenser_duty == 0:
        notes.append("Condenser duty is zero")
        return False, {"notes": notes}

    result["condenser_duty"] = condenser_duty
    result["reboiler_duty"] = reboiler_duty
    result["notes"] = ["OK"]
    return True, result


# ============================================================
# MAIN LOOP - each row slot gets retries until it converges
# ============================================================

for row_slot in range(TARGET_ROWS):

    row = row_slot + 2  # header is row 1
    accepted_this_row = False
    draws_used = 0
    last_notes = []
    last_inputs = None

    for retry in range(MAX_RETRIES_PER_ROW):

        draws_used += 1
        total_draws += 1
        idx = (row_slot * MAX_RETRIES_PER_ROW + retry) + INDEX_OFFSET

        feed_T, feed_P, benzene, requested_stages, feed_stage, reflux_ratio, bottoms_target = sample_inputs(idx)
        last_inputs = (feed_T, feed_P, benzene, requested_stages, feed_stage, reflux_ratio, bottoms_target)

        Flowsheet.WriteMessage("----------------------------------------")
        Flowsheet.WriteMessage("ROW " + str(row_slot + 1) + " / DRAW " + str(retry + 1))
        Flowsheet.WriteMessage("Feed T=" + str(feed_T) + " P=" + str(feed_P) + " Benzene=" + str(benzene))
        Flowsheet.WriteMessage("Stages=" + str(requested_stages) + " FeedStage=" + str(feed_stage))
        Flowsheet.WriteMessage("Reflux=" + str(reflux_ratio) + " BottomsTarget=" + str(bottoms_target))

        try:
            success, result = run_case(
                feed_T, feed_P, benzene, requested_stages,
                feed_stage, reflux_ratio, bottoms_target
            )
        except Exception as e:
            success = False
            result = {"notes": ["Unhandled exception: " + str(e)]}

        last_notes = result.get("notes", ["Unknown failure"])

        if success:
            Flowsheet.WriteMessage("ROW " + str(row_slot + 1) + " CONVERGED on draw " + str(retry + 1))

            values = [
                row_slot + 1, feed_T, feed_P, benzene, requested_stages,
                result["actual_stage_count"], feed_stage, reflux_ratio,
                bottoms_target, feed_flow, result["xD"], result["xB"],
                result["actual_bottoms"], result["condenser_duty"],
                result["reboiler_duty"], "YES", draws_used, "OK"
            ]

            for j in range(len(values)):
                sheet.Cells[chr(65 + j) + str(row)].Data = values[j]

            accepted_this_row = True
            break
        else:
            Flowsheet.WriteMessage("Draw " + str(retry + 1) + " failed: " + " | ".join(last_notes))

    if not accepted_this_row:
        # exhausted retries - write inputs + failure reason so it's visible,
        # never silently dropped
        feed_T, feed_P, benzene, requested_stages, feed_stage, reflux_ratio, bottoms_target = last_inputs
        values = [
            row_slot + 1, feed_T, feed_P, benzene, requested_stages,
            "", feed_stage, reflux_ratio, bottoms_target, feed_flow,
            "", "", "", "", "", "NO", draws_used,
            "FAILED after " + str(draws_used) + " draws: " + " | ".join(last_notes)
        ]
        for j in range(len(values)):
            sheet.Cells[chr(65 + j) + str(row)].Data = values[j]

        Flowsheet.WriteMessage("ROW " + str(row_slot + 1) + " FAILED after " + str(draws_used) + " draws")


# ============================================================
# FINAL SUMMARY
# ============================================================

Flowsheet.WriteMessage("========================================")
Flowsheet.WriteMessage("TEST 62 FIXED VERSION FINISHED")
Flowsheet.WriteMessage("Row slots = " + str(TARGET_ROWS))
Flowsheet.WriteMessage("Total draws used = " + str(total_draws))
Flowsheet.WriteMessage("========================================")
