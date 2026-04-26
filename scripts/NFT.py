from scripts.blockchain import Blockchain
from scripts.certificate import Certificate
from scripts.block import Block
from scripts.timestamp import now
from scripts.smart_contract import SmartContractDefinition, SmartContractWritingOperation, WritingOperationArguments
import random
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class NFT:
    def __init__(self, token_id, metadata, ownerPublicKey):
        self.token_id = token_id    # Identifiant unique du NFT
        self.metadata = metadata   # données dans le NFT (image,description...)
        self.ownerPublicKey = ownerPublicKey

    def display(self):
        #représentation simple du NFT
        return {
            'token_id': self.token_id,
            'metadata': self.metadata,
            'owner': self.ownerPublicKey[-16:]  # Affichage partiel pour lisibilité
        }
    

class Collection(SmartContractDefinition):
    def __init__(self, ownerPublicKey, name, limit, mintDuration):
        # On passe l'état initial sous forme d'un dictionnaire pour plus de clarté
        initialState = {
            "name": name,
            "creation": now(),
            "limit": limit,
            "mintDuration": mintDuration
        }
        # Le deuxième argument, sourceCode, pourra être remplacé par le code du smart contract (ici simplifié)
        super().__init__(ownerPublicKey, "Collection SmartContract", initialState)
        self.name = name
        self.ownerPublicKey = ownerPublicKey
        self.limit = limit
        self.mintDuration = mintDuration
        self.mintStart = None  # timestamp début de minting
        self.mintEnd = None    # timestamp de fin
        self.nftRegistry = {}  # dictionnaire token_id -> NFT
        self.nextTokenId = 1   # identifiant du prochain NFT à créer
        self.blockchain = Blockchain()  # blockchain pour enregistrer les opérations
        self.mintingOpen = False  # indique si la période de minting est ouverte

        # Seul le propriétaire est autorisé par défaut à mint
        self.authorizedMinters = set([ownerPublicKey])
        # Chargement des images disponibles pour les NFT
        self.imagePath = os.path.join(BASE_DIR, "..", "imprimerie")
        self.availableImages = [file for file in os.listdir(self.imagePath) 
                                if file.lower().endswith((".png", ".jpg", ".webp"))]



    # méthodes : ajouter, retirer, autoriser minting, mint, transferer

    def add_minter(self, userPublicKey, otherPublicKey):
        # ajout d'un minter par se clé publique
        if otherPublicKey != self.ownerPublicKey:
            raise Exception("Pas autorisé à ajouter un minter")
        self.authorizedMinters.add(userPublicKey)

    def remove_minter(self, userPublicKey, otherPublicKey):
        # retire un minter par sa clé publique 

        if otherPublicKey != self.ownerPublicKey:
            raise Exception("Pas autorisé à retirer un minter")
        self.authorizedMinters.remove(userPublicKey)


    def open_mint(self, userPublicKey):
        # ouvre la période de minting

        # vérification de la clé de l'utilisateur
        if userPublicKey != self.ownerPublicKey:
            raise Exception("Pas autorisé à ouvrir le minting")
        self.mintingOpen = True
        self.mintStart = now()
        self.mintEnd = self.mintStart + self.mintDuration

    
    def mint(self, issuerPublicKey):
        if issuerPublicKey not in self.authorizedMinters:
            raise Exception("Utilisateur non autorisé à mint")
        self.check_mint_period()
        if not self.mintingOpen or now() > self.mintEnd:
            raise Exception("Période de minting fermée")
        if self.nextTokenId > self.limit:
            raise Exception("Limite de NFT atteinte")
        if not self.availableImages:
            raise Exception("Plus de NFT disponibles")
        # Sélection aléatoire d'une image pour le NFT
        metadata = random.choice(self.availableImages)
        self.availableImages.remove(metadata)
        tokenId = self.nextTokenId
        newNFT = NFT(tokenId, metadata, self.ownerPublicKey)
        self.nftRegistry[tokenId] = newNFT
        self.nextTokenId += 1
        return newNFT


    
    @staticmethod
    def mint_certificate(issuerPublicKey: str, targetSmartContract: SmartContractDefinition) -> SmartContractWritingOperation:
    
        return SmartContractWritingOperation(issuerPublicKey, targetSmartContract.hash(), "mint")

    def transfer(self, issuerPublicKey: str, to: str, tokenId: int):
        if tokenId not in self.nftRegistry:
            return None, "NFT introuvable"
        if self.nftRegistry[tokenId].ownerPublicKey == to:
            return None, "Déjà propriétaire"
        if self.nftRegistry[tokenId].ownerPublicKey != issuerPublicKey:
            return None, "Pas autorisé à transférer"
        
        self.nftRegistry[tokenId].ownerPublicKey = to
        return None, None


    @staticmethod
    def transfer_certificate(issuerPublicKey: str, targetSmartContract: SmartContractDefinition, to: str, token_id: int) -> SmartContractWritingOperation:

        return SmartContractWritingOperation(issuerPublicKey, targetSmartContract.hash(), "transfer", [to, token_id])
    
    

    # Affichage de la collection 

    def display(self):
        nfts_display = [nft.display() for nft in self.nftRegistry.values()]
        info_collection = {
            'owner' : self.ownerPublicKey,
            'limit' : self.limit,
            'mintingOpen' : self.mintingOpen,
            'mintStart' : self.mintStart,
            'NFTs' : nfts_display,
            'blockchain' : self.blockchain.display()
        }

        return info_collection
    
    # fermeture de la période de minting

    def check_mint_period(self):
        if self.mintingOpen and now() > self.mintEnd:
            self.mintingOpen = False


        
