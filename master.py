import subprocess
import sys

# ==========================
# STAGE 1
# GENERATE OUTREACH
# ==========================

GENERATION_AGENTS = [
    "agent1.py",
    "agent2.py",
    "agent3.py"
]

for agent in GENERATION_AGENTS:

    print("\n" + "=" * 60)
    print(f"RUNNING {agent}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, agent]
    )

    if result.returncode != 0:

        print(f"\n❌ {agent} FAILED")
        sys.exit(1)

    print(f"\n✅ {agent} COMPLETED")


print("\n" + "=" * 60)
print("GENERATION COMPLETE")
print("=" * 60)

input(
    "\nReview outreach_messages.csv and press ENTER to continue..."
)

# ==========================
# STAGE 2
# OUTREACH
# ==========================

OUTREACH_AGENTS = [
    "linkedin.py",
    "sendemail.py"
]

for agent in OUTREACH_AGENTS:

    print("\n" + "=" * 60)
    print(f"RUNNING {agent}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, agent]
    )

    if result.returncode != 0:

        print(f"\n❌ {agent} FAILED")
        sys.exit(1)

    print(f"\n✅ {agent} COMPLETED")


print("\n🎉 FULL PIPELINE COMPLETED")