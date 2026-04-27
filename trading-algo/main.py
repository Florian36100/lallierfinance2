#!/usr/bin/env python3
"""
Script principal pour exécuter la stratégie de Daily Range Breakout
"""

from config import Config
from strategies import DailyRangeBreakout
from backtesting import Backtest
from utils import DataFetcher
import matplotlib.pyplot as plt
import pandas as pd


def plot_equity_curve(backtest):
    """
    Affiche la courbe d'équité du backtest

    Args:
        backtest: Instance du Backtest
    """
    plt.figure(figsize=(12, 6))
    plt.plot(backtest.equity_curve.index, backtest.equity_curve['equity'], linewidth=2)
    plt.title('Courbe d\'Équité - Daily Range Breakout Strategy', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Capital ($)')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('data/equity_curve.png', dpi=300)
    print("\nGraphique sauvegardé: data/equity_curve.png")
    plt.show()


def plot_price_with_signals(df, title="Price with Trading Signals"):
    """
    Affiche le prix avec les signaux de trading

    Args:
        df: DataFrame avec les données et signaux
        title: Titre du graphique
    """
    plt.figure(figsize=(14, 7))

    # Prix de clôture
    plt.plot(df.index, df['close'], label='Close Price', linewidth=1.5, alpha=0.7)

    # Range de la bougie précédente
    plt.plot(df.index, df['prev_high'], 'g--', label='Previous High', alpha=0.5)
    plt.plot(df.index, df['prev_low'], 'r--', label='Previous Low', alpha=0.5)

    # Signaux d'achat
    buy_signals = df[df['signal'] == 1]
    plt.scatter(buy_signals.index, buy_signals['close'],
                marker='^', color='green', s=100, label='Buy Signal', zorder=5)

    # Signaux de vente
    sell_signals = df[df['signal'] == -1]
    plt.scatter(sell_signals.index, sell_signals['close'],
                marker='v', color='red', s=100, label='Sell Signal', zorder=5)

    plt.title(title, fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Price (USDT)')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('data/price_signals.png', dpi=300)
    print("Graphique sauvegardé: data/price_signals.png")
    plt.show()


def main():
    """
    Fonction principale
    """
    print("="*70)
    print("DAILY RANGE BREAKOUT - ALGORITHME DE TRADING CRYPTO")
    print("="*70)

    # 1. Configuration
    print(f"\n[1] Configuration")
    print(f"    Symbol: {Config.SYMBOL}")
    print(f"    Timeframe: {Config.TIMEFRAME}")
    print(f"    Initial Capital: ${Config.INITIAL_CAPITAL:,.2f}")

    # 2. Télécharger les données
    print(f"\n[2] Téléchargement des données...")
    fetcher = DataFetcher(exchange_name=Config.EXCHANGE)

    # Option 1: Télécharger des nouvelles données
    df = fetcher.fetch_historical_data(
        symbol=Config.SYMBOL,
        timeframe=Config.TIMEFRAME,
        start_date=Config.BACKTEST_START_DATE,
        end_date=Config.BACKTEST_END_DATE
    )

    # Sauvegarder les données
    if df is not None:
        fetcher.save_to_csv(df, f"{Config.SYMBOL.replace('/', '_')}_{Config.TIMEFRAME}.csv")
    else:
        print("Erreur lors du téléchargement des données")
        return

    # Option 2: Charger des données existantes
    # df = fetcher.load_from_csv(f"{Config.SYMBOL.replace('/', '_')}_{Config.TIMEFRAME}.csv")

    if df is None:
        print("Aucune donnée disponible")
        return

    # 3. Initialiser la stratégie
    print(f"\n[3] Initialisation de la stratégie Daily Range Breakout")
    strategy = DailyRangeBreakout(
        lookback_period=1,           # Regarder la bougie précédente
        use_confirmation=True,        # Attendre la confirmation
        min_range_pct=0.5,           # Range minimum de 0.5%
        use_volume_filter=False      # Pas de filtre de volume
    )

    # 4. Générer les signaux
    print(f"\n[4] Génération des signaux de trading...")
    df_with_signals = strategy.generate_signals(df)

    # Afficher un résumé des signaux
    summary = strategy.get_trading_summary()
    print(f"\n    Total signaux: {summary['total_signals']}")
    print(f"    Signaux d'achat (LONG): {summary['buy_signals']}")
    print(f"    Signaux de vente (SHORT): {summary['sell_signals']}")

    # 5. Exécuter le backtest
    print(f"\n[5] Exécution du backtest...")
    backtest = Backtest(
        strategy=strategy,
        initial_capital=Config.INITIAL_CAPITAL,
        commission=Config.MAKER_FEE
    )

    results = backtest.run(
        df=df_with_signals,
        stop_loss_pct=Config.STOP_LOSS_PERCENT,
        take_profit_pct=Config.TAKE_PROFIT_PERCENT
    )

    # 6. Afficher les résultats
    print(f"\n[6] Résultats du backtest")
    backtest.print_results()

    # 7. Afficher les trades
    trades_df = backtest.get_trades_df()
    if not trades_df.empty:
        print("\n[7] Derniers trades:")
        print(trades_df[['entry_date', 'exit_date', 'type', 'entry_price', 'exit_price', 'pnl', 'pnl_pct', 'exit_reason']].tail(10))

        # Sauvegarder les trades
        trades_df.to_csv('data/trades.csv', index=False)
        print("\nTrades sauvegardés: data/trades.csv")

    # 8. Visualisations
    print("\n[8] Génération des graphiques...")
    plot_equity_curve(backtest)
    plot_price_with_signals(df_with_signals, f"Daily Range Breakout - {Config.SYMBOL}")

    print("\n" + "="*70)
    print("BACKTEST TERMINÉ")
    print("="*70)


if __name__ == "__main__":
    main()
