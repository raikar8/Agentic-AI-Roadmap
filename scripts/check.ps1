# Run everything CI runs, on your Windows laptop:   .\scripts\check.ps1
# (activate your venv first:  .\.venv\Scripts\Activate.ps1)
$ErrorActionPreference = "Stop"
Write-Host "1/4 Lint" -ForegroundColor Cyan
ruff check .
Write-Host "2/4 Tests (app, content quality, agentlab, projects)" -ForegroundColor Cyan
python -m pytest -q
Write-Host "3/4 Exercise reference solutions" -ForegroundColor Cyan
$env:AGENTLAB_TARGET = "solutions"; python -m pytest -q tests\exercises; Remove-Item Env:AGENTLAB_TARGET
Write-Host "4/4 Capstones offline" -ForegroundColor Cyan
python -m projects.research_crew.run --offline --fresh --approve --checkpoint runs\check\state.json | Out-Null
python -m projects.research_crew.evals.run_evals
python -m projects.career_agent.run injection-demo | Out-Null
Write-Host "All checks passed." -ForegroundColor Green
