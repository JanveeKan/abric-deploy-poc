# Fabric Deployment PoC - two approaches, same items

Sample items (in `fabric_items/`): a Lakehouse, a Notebook, and a Variable Library with TEST/PROD value sets.
The notebook prints the variable-library values, so after each deployment you can run it and see which
environment you landed in. That is the pass/fail test for both approaches.

## One-time setup (shared)
1. Create 3 workspaces: `PoC_Dev`, `PoC_Test`, `PoC_Prod` (all on a Fabric capacity).
2. Create a Git repo (Azure DevOps or GitHub), copy `fabric_items/` into it.
3. In `PoC_Dev` -> Workspace settings -> Git integration, connect to the repo/branch, folder `/fabric_items`, then **Update all**.
4. Open `NB_Hello_Fabric` in Dev, run it, confirm it prints `DEV`.

## Approach A - Git + Fabric Deployment Pipelines (built-in)
1. Workspaces -> **Deployment pipelines** -> New pipeline `PoC_Pipeline` with 3 stages: Development, Test, Production.
2. Assign `PoC_Dev`, `PoC_Test`, `PoC_Prod` to the stages.
3. Click **Deploy** Development -> Test. Use **Compare** first to review changes.
4. In `PoC_Test`, open the `VL_Config` library and set the **active value set to TEST** (one-time per workspace; the active set is not overwritten by later deployments).
5. Run the notebook in Test -> expect `TEST`. Repeat for Production -> expect `PROD`.
6. Automation check: `python approach_a_deployment_pipelines/trigger_deployment.py --pipeline_id <GUID> --source Development --target Test`
   (pipeline GUID is in the pipeline URL).

## Approach B - Git + fabric-cicd (code-first, CI/CD)
1. `pip install fabric-cicd azure-identity` (Python 3.9-3.12 officially; use `--ignore-requires-python` on 3.13+).
2. Local run: `az login`, then
   `python approach_b_fabric_cicd/deploy.py --workspace_id <TEST_WS_GUID> --environment TEST`
3. Set the active value set on `VL_Config` in the target workspace (one-time), run the notebook -> expect `TEST`.
4. CI run: create an Azure service principal, enable the tenant setting "Service principals can use Fabric APIs", add the SP as Contributor on Test/Prod workspaces, store its secret in Key Vault, then import `approach_b_fabric_cicd/azure-pipelines.yml`. Add an approval check on the `fabric-prod` environment.
5. Merge a small notebook change to `main` and confirm Test deploys automatically and Prod waits for approval.

## Comparison sheet (fill in from your runs)
| Criteria | A: Deployment pipelines | B: fabric-cicd |
|---|---|---|
| Setup time | | |
| Skills needed | UI-driven | Python + YAML + service principal |
| Deploy time (Dev->Test) | | |
| Item types that worked | | |
| Per-env config (variable library / parameter.yml) | | |
| Approvals / gates | Deployment rules + permissions | ADO Environments / GitHub environments |
| Rollback | | |
| Failure messages / debuggability | | |
| Fits our client projects? | | |

## Things to verify during the PoC (not tested here)
- Item definition formats (`notebook-content.py`, variable library JSON) were written from the documented Git format; if Fabric rejects one on **Update all**, commit a fresh copy from Dev and diff it against these files.
- Whether fabric-cicd sets the variable library active value set for you in your installed version. If not, set it manually or via the REST API.
- Notebook default-lakehouse binding between stages if you later hardcode lakehouse IDs (`parameter.yml` handles this).
