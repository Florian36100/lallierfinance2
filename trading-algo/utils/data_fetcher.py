import ccxt
import pandas as pd
from datetime import datetime, timedelta
import time


class DataFetcher:
    """
    Classe pour télécharger les données de marché depuis les exchanges crypto
    """

    def __init__(self, exchange_name='binance'):
        """
        Initialize DataFetcher

        Args:
            exchange_name: Nom de l'exchange (default: 'binance')
        """
        self.exchange_name = exchange_name
        self.exchange = getattr(ccxt, exchange_name)()

    def fetch_ohlcv(self, symbol='BTC/USDT', timeframe='1d', since=None, limit=1000):
        """
        Télécharge les données OHLCV

        Args:
            symbol: Paire de trading (default: 'BTC/USDT')
            timeframe: Période (1m, 5m, 15m, 1h, 4h, 1d, etc.)
            since: Timestamp de début (optionnel)
            limit: Nombre de bougies à récupérer (default: 1000)

        Returns:
            DataFrame avec colonnes: timestamp, open, high, low, close, volume
        """
        print(f"Fetching {symbol} data from {self.exchange_name}...")

        try:
            ohlcv = self.exchange.fetch_ohlcv(
                symbol=symbol,
                timeframe=timeframe,
                since=since,
                limit=limit
            )

            # Convertir en DataFrame
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )

            # Convertir timestamp en datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)

            print(f"Successfully fetched {len(df)} candles")
            print(f"Date range: {df.index[0]} to {df.index[-1]}")

            return df

        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    def fetch_historical_data(self, symbol='BTC/USDT', timeframe='1d', start_date=None, end_date=None):
        """
        Télécharge des données historiques sur une période spécifique

        Args:
            symbol: Paire de trading
            timeframe: Période
            start_date: Date de début (string format 'YYYY-MM-DD')
            end_date: Date de fin (string format 'YYYY-MM-DD')

        Returns:
            DataFrame avec les données OHLCV
        """
        # Convertir les dates en timestamps
        if start_date:
            start_timestamp = int(pd.Timestamp(start_date).timestamp() * 1000)
        else:
            # Par défaut: 1 an en arrière
            start_timestamp = int((datetime.now() - timedelta(days=365)).timestamp() * 1000)

        if end_date:
            end_timestamp = int(pd.Timestamp(end_date).timestamp() * 1000)
        else:
            end_timestamp = int(datetime.now().timestamp() * 1000)

        # Calculer le nombre de bougies nécessaires
        timeframe_ms = {
            '1m': 60000,
            '5m': 300000,
            '15m': 900000,
            '1h': 3600000,
            '4h': 14400000,
            '1d': 86400000
        }

        ms_per_candle = timeframe_ms.get(timeframe, 86400000)
        num_candles = (end_timestamp - start_timestamp) // ms_per_candle

        print(f"Fetching approximately {num_candles} candles...")

        # Télécharger les données par lots
        all_data = []
        current_timestamp = start_timestamp
        limit = 1000  # Maximum par requête

        while current_timestamp < end_timestamp:
            try:
                data = self.fetch_ohlcv(
                    symbol=symbol,
                    timeframe=timeframe,
                    since=current_timestamp,
                    limit=limit
                )

                if data is None or len(data) == 0:
                    break

                all_data.append(data)

                # Mettre à jour le timestamp pour la prochaine requête
                current_timestamp = int(data.index[-1].timestamp() * 1000) + ms_per_candle

                # Respecter les limites de rate
                time.sleep(self.exchange.rateLimit / 1000)

                # Arrêter si on a dépassé la date de fin
                if current_timestamp >= end_timestamp:
                    break

            except Exception as e:
                print(f"Error during batch fetch: {e}")
                break

        if len(all_data) == 0:
            print("No data fetched")
            return None

        # Combiner toutes les données
        df = pd.concat(all_data)

        # Supprimer les doublons
        df = df[~df.index.duplicated(keep='first')]

        # Filtrer pour la plage de dates demandée
        if start_date:
            df = df[df.index >= start_date]
        if end_date:
            df = df[df.index <= end_date]

        print(f"\nTotal candles fetched: {len(df)}")
        print(f"Final date range: {df.index[0]} to {df.index[-1]}")

        return df

    def save_to_csv(self, df, filename):
        """
        Sauvegarde les données dans un fichier CSV

        Args:
            df: DataFrame à sauvegarder
            filename: Nom du fichier
        """
        filepath = f"data/{filename}"
        df.to_csv(filepath)
        print(f"Data saved to {filepath}")

    def load_from_csv(self, filename):
        """
        Charge les données depuis un fichier CSV

        Args:
            filename: Nom du fichier

        Returns:
            DataFrame avec les données
        """
        filepath = f"data/{filename}"
        try:
            df = pd.read_csv(filepath, index_col='timestamp', parse_dates=True)
            print(f"Data loaded from {filepath}")
            print(f"Loaded {len(df)} candles")
            return df
        except Exception as e:
            print(f"Error loading data: {e}")
            return None
