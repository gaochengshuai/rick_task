#!/usr/bin/env python3
"""
模拟 harbor run -p <path> -a oracle 命令的完整流程
"""
import subprocess
import sys
import os
import json
from pathlib import Path
from datetime import datetime

def run_command(cmd, cwd=None):
    """执行命令并返回输出"""
    print(f"\n>>> {cmd}")
    result = subprocess.run(
        cmd, 
        shell=True, 
        cwd=cwd, 
        capture_output=True, 
        text=True,
        encoding='utf-8',
        errors='ignore'
    )
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode == 0, result.stdout, result.stderr

def main():
    # 获取任务路径
    task_path = sys.argv[1] if len(sys.argv) > 1 else "."
    task_path = Path(task_path).resolve()
    
    print("=" * 80)
    print("🚀 Harbor Run Simulator (Oracle Agent)")
    print("=" * 80)
    print(f"Task Path: {task_path}")
    print(f"Agent: oracle")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Step 1: Build Docker Image
    print("\n[1/5] Building Docker image...")
    success, stdout, stderr = run_command(
        "docker build -t rick_task_env environment/",
        cwd=str(task_path)
    )
    if not success:
        print("❌ Build failed!")
        sys.exit(1)
    print("✅ Build successful")
    
    # Step 2: Create jobs directory structure
    timestamp = datetime.now().strftime("%Y-%m-%d__%H-%M-%S")
    job_id = f"rick_task__{timestamp.replace('-', '').replace(':', '').replace(' ', '')}"
    jobs_dir = task_path / "jobs" / timestamp / job_id
    
    agent_dir = jobs_dir / "agent"
    verifier_dir = jobs_dir / "verifier"
    
    agent_dir.mkdir(parents=True, exist_ok=True)
    verifier_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n[2/5] Created job directory: {jobs_dir.relative_to(task_path)}")
    
    # Step 3: Execute solve.sh and test.sh in the same container session
    print("\n[3/5] Executing solve.sh (Agent)...")
    solution_path = task_path / "solution"
    tests_path = task_path / "tests"
    
    # Create a combined execution script inside the container
    docker_cmd = (
        f'docker run --rm '
        f'-v "{solution_path}:/solution:ro" '
        f'-v "{tests_path}:/tests:ro" '
        f'rick_task_env bash -c "'
        f"bash /solution/solve.sh && "
        f"echo SOLVE_DONE && "
        f"test -f /app/output.json && echo OUTPUT_EXISTS && "
        f'bash /tests/test.sh"'
    )
    
    success, stdout, stderr = run_command(docker_cmd)
    
    # Save agent output (solve.sh part)
    if "SOLVE_DONE" in stdout:
        agent_output = stdout.split("SOLVE_DONE")[0] + "SOLVE_DONE"
        test_output = stdout.split("SOLVE_DONE")[1] if "SOLVE_DONE" in stdout else ""
    else:
        agent_output = stdout
        test_output = ""
    
    (agent_dir / "oracle.txt").write_text(agent_output, encoding='utf-8')
    exit_code = 0 if success else 1
    (agent_dir / "exit-code.txt").write_text(str(exit_code), encoding='utf-8')
    
    if not success:
        print("❌ Execution failed!")
        (verifier_dir / "reward.txt").write_text("0.0", encoding='utf-8')
        sys.exit(1)
    
    print("✅ solve.sh executed successfully")
    
    # Check if output.json was generated
    if "OUTPUT_EXISTS" not in stdout:
        print("❌ output.json not generated!")
        (verifier_dir / "reward.txt").write_text("0.0", encoding='utf-8')
        sys.exit(1)
    
    print("✅ output.json generated")
    
    # Step 4: Check test results and reward
    print("\n[4/5] Checking test results...")
    
    # Save test output
    (verifier_dir / "test-stdout.txt").write_text(test_output, encoding='utf-8')
    
    # Check if tests passed by looking for test results
    test_passed = "5 passed" in test_output or ("passed" in test_output.lower() and "failed" not in test_output.lower())
    
    if not test_passed:
        print("❌ Tests failed!")
        reward = "0.0"
    else:
        print("✅ All tests passed!")
        reward = "1.0"
    
    # Write reward
    (verifier_dir / "reward.txt").write_text(reward, encoding='utf-8')
    print(f"💰 Reward: {reward}")
    
    # Step 5: Generate result.json
    print("\n[5/5] Generating result.json...")
    
    result = {
        "task": "rick_task",
        "job_id": job_id,
        "timestamp": timestamp,
        "agent": "oracle",
        "status": "success" if reward == "1.0" else "failed",
        "reward": float(reward),
        "agent_execution": {
            "exit_code": exit_code,
            "output_file": str(agent_dir / "oracle.txt")
        },
        "verifier": {
            "test_passed": success,
            "output_file": str(verifier_dir / "test-stdout.txt"),
            "reward_file": str(verifier_dir / "reward.txt")
        }
    }
    
    result_file = jobs_dir.parent / "result.json"
    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Result saved to: {result_file.relative_to(task_path)}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 Execution Summary")
    print("=" * 80)
    print(f"Status: {'✅ SUCCESS' if reward == '1.0' else '❌ FAILED'}")
    print(f"Reward: {reward}")
    print(f"Job Directory: {jobs_dir.relative_to(task_path)}")
    print(f"Result File: {result_file.relative_to(task_path)}")
    print("=" * 80)
    
    if reward == "1.0":
        print("\n🎉 Congratulations! All tests passed!")
        print("\nYou can now check:")
        print(f"  - Agent output: {agent_dir / 'oracle.txt'}")
        print(f"  - Test output: {verifier_dir / 'test-stdout.txt'}")
        print(f"  - Reward: {verifier_dir / 'reward.txt'}")
        print(f"  - Result: {result_file}")
    else:
        print("\n⚠️  Tests failed. Please check the logs:")
        print(f"  - Agent output: {agent_dir / 'oracle.txt'}")
        print(f"  - Test output: {verifier_dir / 'test-stdout.txt'}")
    
    sys.exit(0 if reward == "1.0" else 1)

if __name__ == "__main__":
    main()
