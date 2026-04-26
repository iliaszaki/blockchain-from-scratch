from scripts.certificate import Certificate
class SmartContractDefinition(Certificate):
    def __init__(self, issuerPublicKey, sourceCode, initialState=None):
        super().__init__(issuerPublicKey)
        self.sourceCode = sourceCode
        self.initialState = initialState 

    def build_payload(self):
        payload = super().build_payload()
        payload['sourceCode'] = self.sourceCode  
        payload['initialState'] = self.initialState
        return payload

    def instantiate_contract(self):
        local_scope = {'time': __import__('time')}
        exec(self.sourceCode, {}, local_scope)
        SmartContractClass = local_scope.get("SmartContract")
    
        if SmartContractClass is None:
            raise Exception("SmartContract class not found!")

        return SmartContractClass(self.issuerPublicKey)

    @staticmethod
    def get_smart_contract_at_current_state(blockchain, targetSmartContractHash):
        contract_instance = None
        writing_operations = []

        for block in blockchain.blockList:
            for certificate in block.certificateList:
                if isinstance(certificate, SmartContractDefinition) and certificate.hash() == targetSmartContractHash:
                    contract_instance = certificate.instantiate_contract()
                elif isinstance(certificate, SmartContractWritingOperation) and certificate.targetSmartContractHash == targetSmartContractHash:
                    writing_operations.append(certificate)

        if contract_instance is None:
            return None

        writing_operations.sort(key=lambda x: x.timestamp)

        for operation in writing_operations:
            operation.apply_on_contract(contract_instance)

        return contract_instance
    


class WritingOperationArguments():
    def __init__(self, issuerPublicKey: str, timestamp: int):
        self.issuerPublicKey = issuerPublicKey
        self.timestamp = timestamp
 

class SmartContractWritingOperation(Certificate):
    def __init__(self, issuerPublicKey, targetSmartContractHash, targetFunctionName, functionArgumentList):
        super().__init__(issuerPublicKey)
        self.targetSmartContractHash = targetSmartContractHash
        self.targetFunctionName = targetFunctionName
        self.functionArgumentList = functionArgumentList

    def build_payload(self):
        payload = super().build_payload()
        payload["targetSmartContractHash"] = self.targetSmartContractHash
        payload["targetFunctionName"] = self.targetFunctionName
        payload["functionArgumentList"] = self.functionArgumentList
        return payload
    
    def apply_on_contract(self, contractPythonObject):
      function_to_call = getattr(contractPythonObject, self.targetFunctionName, None)
      if function_to_call:
        function_to_call(self.issuerPublicKey, *self.functionArgumentList)
