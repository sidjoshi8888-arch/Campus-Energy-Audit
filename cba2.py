
import datetime
import statistics
import functools


# 1. DECORATOR FOR AUDIT LOGGING
def audit_logger(func):

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(
            f"[AUDIT] Running {func.__name__} "
            f"at {datetime.datetime.now()}"
        )
        return func(*args, **kwargs)

    return wrapper


# 2. OOP & DATA STRUCTURES
class EnergySensor:

    def __init__(self, block_name, threshold_kwh):
        self.block_name = block_name
        self.threshold_kwh = threshold_kwh

        self.all_readings = []

    def ingest_data(self, raw_data):
        """
        raw_data is a list of tuples: (hour_int, kwh_float)
        Valid hours are 0 to 23.
        Negative kwh values are sensor glitches.
        """

        for entry in raw_data:
            
            if not isinstance(entry, (tuple, list)) or len(entry) != 2:
                continue

            hour, kwh = entry

            if not isinstance(hour, int) or not 0 <= hour <= 23:
                continue

            if not isinstance(kwh, (int, float)) or kwh < 0:
                continue

            self.all_readings.append((hour, kwh))


# 3. GENERATOR FOR MEMORY-EFFICIENT STREAMING
def spike_stream(readings, threshold):
    """
    Yields tuples of (hour, kwh)
    where kwh strictly exceeds threshold.
    """

    for hour, kwh in readings:
        if kwh > threshold:
            yield (hour, kwh)


# 4. CAMPUS AUDIT REPORT
class CampusAuditReport(EnergySensor):

    def __init__(self, block_name, threshold_kwh, tariff_rate=8.5):

        super().__init__(block_name, threshold_kwh)

        self.tariff_rate = tariff_rate

    @audit_logger
    def generate_summary(self):
        """
        Generates a complete energy audit summary.
        """

        consumption = [
            kwh for hour, kwh in self.all_readings
        ]

        # 1. Calculate total consumption
        total_kwh = sum(consumption)

        # 2. Calculate total electricity cost
        total_cost = total_kwh * self.tariff_rate

        # 3. Count spike events using generator
        spikes = list(
            spike_stream(
                self.all_readings,
                self.threshold_kwh
            )
        )

        spike_count = len(spikes)

        # 4. Find peak consumption among spike events
        peak_kwh = max(
            (kwh for hour, kwh in spikes),
            default=0.0
        )

        # 5. Calculate mean hourly consumption safely
        mean_consumption = (
            statistics.mean(consumption)
            if consumption else 0.0
        )

        # 6. Return structured audit report
        return {
            "block_name": self.block_name,
            "total_kwh": total_kwh,
            "total_cost": total_cost,
            "spike_count": spike_count,
            "peak_kwh": peak_kwh,
            "mean_hourly_consumption": mean_consumption
        }


# 5. TEST HARNESS (ORIGINAL TEST INPUTS)
if __name__ == "__main__":

    cs_block = CampusAuditReport(
        "Computer Science Block",
        threshold_kwh=50.0,
        tariff_rate=9.0
    )

    admin_block = CampusAuditReport(
        "Admin Block",
        threshold_kwh=30.0
    )

    cs_data = [
        (0, 42.5),
        (1, -15.0),
        (2, 55.0),
        (25, 60.0),
        (3, 50.0),
        (4, 72.0)
    ]

    admin_data = [
        (0, 20.0),
        (1, 35.0)
    ]

    cs_block.ingest_data(cs_data)
    admin_block.ingest_data(admin_data)

    assert len(cs_block.all_readings) == 4
    assert len(admin_block.all_readings) == 2

    stream = spike_stream(
        cs_block.all_readings,
        cs_block.threshold_kwh
    )

    assert hasattr(stream, '__next__')

    assert list(stream) == [
        (2, 55.0),
        (4, 72.0)
    ]

    assert (
        cs_block.generate_summary.__name__
        == "generate_summary"
    )

    report = cs_block.generate_summary()

    assert isinstance(report, dict)
    assert report.get("total_kwh") == 219.5

    print("\n========== CAMPUS ENERGY AUDIT REPORT ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nAll assertions passed!")
