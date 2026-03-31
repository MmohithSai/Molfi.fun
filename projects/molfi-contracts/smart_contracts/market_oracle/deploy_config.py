import json
import logging
from pathlib import Path

import algokit_utils
from algokit_utils import AlgorandClient
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

def deploy() -> None:
    from smart_contracts.artifacts.market_oracle.market_oracle_client import (
        CreateArgs,
        MarketOracleFactory,
        MarketOracleMethodCallCreateParams,
    )

    load_dotenv()
    algorand = AlgorandClient.default_localnet()
    
    # We use localnet dispenser for local dev deployment
    deployer = algorand.account.localnet_dispenser()

    factory = algorand.client.get_typed_app_factory(
        MarketOracleFactory, default_sender=deployer.address
    )

    logger.info("Deploying Market Oracle...")

    # We fund the app address with some ALGO for box storage when deploying
    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.UpdateApp,
        on_schema_break=algokit_utils.OnSchemaBreak.ReplaceApp,
        create_params=MarketOracleMethodCallCreateParams(
            args=CreateArgs(operator=deployer.address)
        ),
    )
    
    # Fund the contract with ALGO so it can afford box storage for prices
    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        algorand.send.payment(
            algokit_utils.PaymentParams(
                amount=algokit_utils.AlgoAmount(algo=1),  # 1 ALGO for ample box storage buffer
                sender=deployer.address,
                receiver=app_client.app_address,
            )
        )

    logger.info(f"Deployed MarketOracle ({app_client.app_id}) successfully.")

    # Save to deployed_ids.json
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    deployed_ids_file = root_dir / "deployed_ids.json"
    
    data = {}
    if deployed_ids_file.exists():
        with open(deployed_ids_file, "r") as f:
            data = json.load(f)
            
    data["NEXT_PUBLIC_ORACLE_APP_ID"] = app_client.app_id
    
    with open(deployed_ids_file, "w") as f:
        json.dump(data, f, indent=4)
        
    logger.info(f"Saved Market Oracle App ID to {deployed_ids_file}")
