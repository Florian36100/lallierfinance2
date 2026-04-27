#!/usr/bin/env python3
"""
Script d'exemple pour tester rapidement la stratégie Daily Range Breakout
"""

import pandas as pd
import numpy as np
from strategies import DailyRangeBreakout
from backtesting import Backtest


def create_sample_data():
    """
    Crée des données de test synthétiques pour tester la stratégie
    """
    np.random.seed(42)

    # Générer 100 jours de données
    dates = pd.date_range(start='2023-01-01', periods=100, freq='D')

    # Prix de base avec tendance haussière
    base_price = 30000
    trend = np.linspace(0, 5000, 100)
    noise = np.random.randn(100) * 500

    close = base_price + trend + noise

    # Générer OHLC cohérents
    high = close + np.abs(np.random.randn(100) * 200)
    low = close - np.abs(np.random.randn(100) * 200)
    open_price = close + np.random.randn(100) * 100
    volume = np.random.randint(1000, 10000, 100)

    df = pd.DataFrame({
        'open': open_price,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    }, index=dates)

    return df


def main():
    """
    Test rapide de la stratégie
    """
    print("="*60)
    print("TEST RAPIDE - Daily Range Breakout Strategy")
    print("="*60)

    # 1. Créer des données de test
    print("\n[1] Création de données de test...")
    df = create_sample_data()
    print(f"    Données générées: {len(df)} bougies")
    print(f"    Période: {df.index[0]} à {df.index[-1]}")

    # 2. Initialiser la stratégie
    print("\n[2] Initialisation de la stratégie...")
    strategy = DailyRangeBreakout(
        lookback_period=1,
        use_confirmation=True,
        min_range_pct=0.3,
        use_volume_filter=False
    )

    # 3. Générer les signaux
    print("\n[3] Génération des signaux...")
    df_with_signals = strategy.generate_signals(df)

    summary = strategy.get_trading_summary()
    print(f"\n    Signaux générés:")
    print(f"    - Achats (LONG): {summary['buy_signals']}")
    print(f"    - Ventes (SHORT): {summary['sell_signals']}")
    print(f"    - Total: {summary['total_signals']}")

    # 4. Backtest
    print("\n[4] Exécution du backtest...")
    backtest = Backtest(
        strategy=strategy,
        initial_capital=10000,
        commission=0.001
    )

    results = backtest.run(
        df=df_with_signals,
        stop_loss_pct=2.0,
        take_profit_pct=5.0
    )

    # 5. Résultats
    backtest.print_results()

    # 6. Détails des trades
    trades_df = backtest.get_trades_df()
    if not trades_df.empty:
        print("\nPremiers trades:")
        print(trades_df[['entry_date', 'type', 'entry_price', 'exit_price', 'pnl', 'pnl_pct']].head())

    print("\n" + "="*60)
    print("TEST TERMINÉ")
    print("="*60)


if __name__ == "__main__":
    main()
