#!/usr/bin/env python3
"""
Script de test pour démontrer la nouvelle logique de stop-loss
basée sur le cours d'ouverture de la bougie
"""

import pandas as pd
import numpy as np
from strategies import DailyRangeBreakout
from backtesting import Backtest


def create_test_scenario():
    """
    Crée un scénario de test avec des bougies vertes et rouges
    pour illustrer la logique du stop-loss
    """
    dates = pd.date_range(start='2024-01-01', periods=20, freq='D')

    # Scénario 1: Bougies vertes (haussières) avec breakout
    # Day 1-5: Base
    # Day 6: Bougie verte qui casse le high → Signal LONG
    # Day 7: Prix descend et casse l'open du Day 6 → Stop-loss activé

    data = {
        'open': [
            30000, 30100, 30050, 30200, 30150,  # Days 1-5: Base
            30300, 30500, 30200, 30800, 30900,  # Days 6-10
            31000, 31200, 31100, 31300, 31400,  # Days 11-15
            31500, 31600, 31550, 31700, 31800   # Days 16-20
        ],
        'high': [
            30200, 30250, 30200, 30350, 30300,
            30700, 30800, 30400, 31000, 31100,
            31300, 31400, 31350, 31500, 31600,
            31700, 31800, 31750, 31900, 32000
        ],
        'low': [
            29900, 30000, 29950, 30100, 30050,
            30200, 30400, 30100, 30700, 30800,
            30900, 31100, 31000, 31200, 31300,
            31400, 31500, 31450, 31600, 31700
        ],
        'close': [
            30100, 30150, 30100, 30250, 30200,
            30600, 30700, 30300, 30950, 31050,  # Day 6: Breakout haussier (close > prev high)
            31200, 31350, 31250, 31450, 31550,
            31650, 31750, 31700, 31850, 31950
        ],
        'volume': [1000] * 20
    }

    df = pd.DataFrame(data, index=dates)
    return df


def analyze_stop_loss_example():
    """
    Analyse un exemple spécifique de stop-loss
    """
    print("="*80)
    print("ANALYSE DE LA LOGIQUE DE STOP-LOSS")
    print("="*80)

    # Créer des données de test
    df = create_test_scenario()

    print("\n[1] Données de test créées:")
    print(df[['open', 'high', 'low', 'close']].head(10))

    # Initialiser la stratégie
    strategy = DailyRangeBreakout(
        lookback_period=1,
        use_confirmation=True,
        min_range_pct=0.3
    )

    # Générer les signaux
    df_signals = strategy.generate_signals(df)

    print("\n[2] Signaux générés:")
    signals = df_signals[df_signals['signal'] != 0][['open', 'close', 'prev_high', 'prev_low', 'signal']]
    if not signals.empty:
        print(signals)
    else:
        print("Aucun signal généré")

    # Analyser les stop-loss
    print("\n[3] Analyse des Stop-Loss:")
    print("-" * 80)

    for idx, row in df_signals.iterrows():
        if row['signal'] != 0:
            signal_type = int(row['signal'])
            signal_name = "LONG (bougie verte)" if signal_type == 1 else "SHORT (bougie rouge)"

            entry_price = strategy.get_entry_price(row, signal_type)
            stop_loss = strategy.get_stop_loss(row, signal_type)
            take_profit = strategy.get_take_profit(row, signal_type)

            print(f"\nDate: {idx.strftime('%Y-%m-%d')}")
            print(f"Signal: {signal_name}")
            print(f"Bougie: Open={row['open']:.2f}, High={row['high']:.2f}, Low={row['low']:.2f}, Close={row['close']:.2f}")
            print(f"")
            print(f"  📊 Prix d'entrée: ${entry_price:.2f}")
            print(f"  🛑 Stop-loss: ${stop_loss:.2f} (cours d'ouverture)")
            print(f"  🎯 Take-profit: ${take_profit:.2f}")
            print(f"  💰 Risque: ${abs(entry_price - stop_loss):.2f}")
            print(f"  🎁 Récompense potentielle: ${abs(take_profit - entry_price):.2f}")
            print(f"  📈 Ratio R/R: {abs(take_profit - entry_price) / abs(entry_price - stop_loss):.2f}")

            if signal_type == 1:
                print(f"\n  ℹ️  Explication:")
                print(f"     La bougie est VERTE (close {row['close']:.2f} > open {row['open']:.2f})")
                print(f"     → Signal LONG car close > prev_high ({row['prev_high']:.2f})")
                print(f"     → Stop-loss placé à l'OPEN ({row['open']:.2f})")
                print(f"     → Si le prix descend sous {row['open']:.2f}, le trade sera clôturé")
            else:
                print(f"\n  ℹ️  Explication:")
                print(f"     La bougie est ROUGE (close {row['close']:.2f} < open {row['open']:.2f})")
                print(f"     → Signal SHORT car close < prev_low ({row['prev_low']:.2f})")
                print(f"     → Stop-loss placé à l'OPEN ({row['open']:.2f})")
                print(f"     → Si le prix monte au-dessus de {row['open']:.2f}, le trade sera clôturé")

            print("-" * 80)

    # Exécuter le backtest
    print("\n[4] Résultats du Backtest avec la nouvelle logique de Stop-Loss:")
    backtest = Backtest(strategy=strategy, initial_capital=10000, commission=0.001)
    results = backtest.run(df_signals, stop_loss_pct=2.0, take_profit_pct=5.0)

    backtest.print_results()

    # Afficher quelques trades
    trades_df = backtest.get_trades_df()
    if not trades_df.empty:
        print("\n[5] Détails des trades:")
        print(trades_df[['entry_date', 'exit_date', 'type', 'entry_price', 'exit_price', 'pnl', 'exit_reason']])

    print("\n" + "="*80)
    print("ANALYSE TERMINÉE")
    print("="*80)
    print("\n📌 Rappel de la règle:")
    print("   • Bougie VERTE → LONG → Stop-loss = cours d'ouverture")
    print("   • Bougie ROUGE → SHORT → Stop-loss = cours d'ouverture")
    print("   • Le trade est clôturé si le prix casse l'open dans le sens opposé")
    print("="*80 + "\n")


if __name__ == "__main__":
    analyze_stop_loss_example()
