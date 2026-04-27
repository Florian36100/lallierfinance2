import pandas as pd
import numpy as np
from datetime import datetime


class Backtest:
    """
    Moteur de backtesting pour tester les stratégies de trading
    """

    def __init__(self, strategy, initial_capital=10000, commission=0.001):
        """
        Initialize Backtest

        Args:
            strategy: Instance de la stratégie à tester
            initial_capital: Capital initial (default: 10000)
            commission: Commission par trade en % (default: 0.1%)
        """
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.commission = commission
        self.trades = []
        self.equity_curve = []
        self.results = {}

    def run(self, df, stop_loss_pct=2.0, take_profit_pct=5.0):
        """
        Exécute le backtest sur les données

        Args:
            df: DataFrame avec les données OHLCV
            stop_loss_pct: Stop-loss en % (default: 2%)
            take_profit_pct: Take-profit en % (default: 5%)

        Returns:
            Dictionnaire avec les résultats du backtest
        """
        # Générer les signaux
        df_with_signals = self.strategy.generate_signals(df)

        # Initialiser les variables
        capital = self.initial_capital
        position = None  # {'type': 1/-1, 'entry_price': float, 'size': float, 'entry_date': datetime}
        equity = [capital]
        dates = [df_with_signals.index[0]]

        # Parcourir les données
        for i in range(len(df_with_signals)):
            row = df_with_signals.iloc[i]
            current_date = df_with_signals.index[i]

            # Si on a une position ouverte, vérifier les conditions de sortie
            if position is not None:
                exit_signal = self._check_exit(row, position, stop_loss_pct, take_profit_pct)

                if exit_signal:
                    # Fermer la position
                    exit_price = row['close']
                    pnl = self._calculate_pnl(position, exit_price)
                    capital += pnl

                    # Enregistrer le trade
                    self.trades.append({
                        'entry_date': position['entry_date'],
                        'exit_date': current_date,
                        'type': 'LONG' if position['type'] == 1 else 'SHORT',
                        'entry_price': position['entry_price'],
                        'exit_price': exit_price,
                        'size': position['size'],
                        'pnl': pnl,
                        'pnl_pct': (pnl / (position['entry_price'] * position['size'])) * 100,
                        'exit_reason': exit_signal
                    })

                    position = None

            # Si pas de position, chercher un signal d'entrée
            if position is None and row['signal'] != 0:
                signal_type = int(row['signal'])

                # Calculer la taille de la position (utiliser 95% du capital disponible)
                position_value = capital * 0.95
                entry_price = row['close']
                size = position_value / entry_price

                # Appliquer la commission
                commission_cost = position_value * self.commission
                capital -= commission_cost

                # Ouvrir la position
                position = {
                    'type': signal_type,
                    'entry_price': entry_price,
                    'size': size,
                    'entry_date': current_date,
                    'stop_loss': self.strategy.get_stop_loss(row, signal_type),
                    'take_profit': self.strategy.get_take_profit(row, signal_type)
                }

            # Calculer la valeur actuelle du portefeuille
            current_equity = capital
            if position is not None:
                unrealized_pnl = self._calculate_pnl(position, row['close'])
                current_equity = capital + unrealized_pnl

            equity.append(current_equity)
            dates.append(current_date)

        # Fermer la dernière position si elle est encore ouverte
        if position is not None:
            last_row = df_with_signals.iloc[-1]
            exit_price = last_row['close']
            pnl = self._calculate_pnl(position, exit_price)
            capital += pnl

            self.trades.append({
                'entry_date': position['entry_date'],
                'exit_date': df_with_signals.index[-1],
                'type': 'LONG' if position['type'] == 1 else 'SHORT',
                'entry_price': position['entry_price'],
                'exit_price': exit_price,
                'size': position['size'],
                'pnl': pnl,
                'pnl_pct': (pnl / (position['entry_price'] * position['size'])) * 100,
                'exit_reason': 'End of backtest'
            })

        # Créer la courbe d'équité
        self.equity_curve = pd.DataFrame({
            'date': dates,
            'equity': equity
        }).set_index('date')

        # Calculer les résultats
        self.results = self._calculate_results(capital)

        return self.results

    def _check_exit(self, row, position, stop_loss_pct, take_profit_pct):
        """
        Vérifie les conditions de sortie

        Args:
            row: Ligne actuelle du DataFrame
            position: Position actuelle
            stop_loss_pct: Stop-loss en %
            take_profit_pct: Take-profit en %

        Returns:
            String indiquant la raison de sortie ou None
        """
        current_price = row['close']
        entry_price = position['entry_price']

        if position['type'] == 1:  # Long
            # Stop-loss
            if position['stop_loss'] and current_price <= position['stop_loss']:
                return 'Stop-loss'

            # Take-profit
            if position['take_profit'] and current_price >= position['take_profit']:
                return 'Take-profit'

            # Vérifier aussi avec les pourcentages
            if current_price <= entry_price * (1 - stop_loss_pct / 100):
                return 'Stop-loss'
            if current_price >= entry_price * (1 + take_profit_pct / 100):
                return 'Take-profit'

        elif position['type'] == -1:  # Short
            # Stop-loss
            if position['stop_loss'] and current_price >= position['stop_loss']:
                return 'Stop-loss'

            # Take-profit
            if position['take_profit'] and current_price <= position['take_profit']:
                return 'Take-profit'

            # Vérifier aussi avec les pourcentages
            if current_price >= entry_price * (1 + stop_loss_pct / 100):
                return 'Stop-loss'
            if current_price <= entry_price * (1 - take_profit_pct / 100):
                return 'Take-profit'

        # Signal de sortie opposé
        if row['signal'] == -position['type']:
            return 'Opposite signal'

        return None

    def _calculate_pnl(self, position, exit_price):
        """
        Calcule le profit/perte d'une position

        Args:
            position: Position actuelle
            exit_price: Prix de sortie

        Returns:
            PnL en valeur absolue
        """
        entry_value = position['entry_price'] * position['size']
        exit_value = exit_price * position['size']

        if position['type'] == 1:  # Long
            pnl = exit_value - entry_value
        else:  # Short
            pnl = entry_value - exit_value

        # Appliquer la commission
        commission_cost = exit_value * self.commission
        pnl -= commission_cost

        return pnl

    def _calculate_results(self, final_capital):
        """
        Calcule les métriques de performance

        Args:
            final_capital: Capital final

        Returns:
            Dictionnaire avec les résultats
        """
        if len(self.trades) == 0:
            return {
                'total_trades': 0,
                'initial_capital': self.initial_capital,
                'final_capital': final_capital,
                'total_return': 0,
                'total_return_pct': 0,
                'message': 'No trades executed'
            }

        trades_df = pd.DataFrame(self.trades)

        # Trades gagnants et perdants
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] < 0]

        # Métriques de base
        total_trades = len(trades_df)
        winning_trades_count = len(winning_trades)
        losing_trades_count = len(losing_trades)
        win_rate = (winning_trades_count / total_trades * 100) if total_trades > 0 else 0

        # Retours
        total_return = final_capital - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        # Profit moyen
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = losing_trades['pnl'].mean() if len(losing_trades) > 0 else 0

        # Profit factor
        gross_profit = winning_trades['pnl'].sum() if len(winning_trades) > 0 else 0
        gross_loss = abs(losing_trades['pnl'].sum()) if len(losing_trades) > 0 else 0
        profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0

        # Drawdown maximum
        equity_values = self.equity_curve['equity'].values
        running_max = np.maximum.accumulate(equity_values)
        drawdown = (equity_values - running_max) / running_max * 100
        max_drawdown = drawdown.min()

        # Sharpe Ratio (simplifié)
        returns = self.equity_curve['equity'].pct_change().dropna()
        sharpe_ratio = (returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0

        return {
            'initial_capital': self.initial_capital,
            'final_capital': round(final_capital, 2),
            'total_return': round(total_return, 2),
            'total_return_pct': round(total_return_pct, 2),
            'total_trades': total_trades,
            'winning_trades': winning_trades_count,
            'losing_trades': losing_trades_count,
            'win_rate': round(win_rate, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown': round(max_drawdown, 2),
            'sharpe_ratio': round(sharpe_ratio, 2)
        }

    def get_trades_df(self):
        """
        Retourne le DataFrame des trades

        Returns:
            DataFrame avec tous les trades
        """
        if len(self.trades) == 0:
            return pd.DataFrame()

        return pd.DataFrame(self.trades)

    def print_results(self):
        """
        Affiche les résultats du backtest
        """
        if not self.results:
            print("No backtest results available. Run the backtest first.")
            return

        print("\n" + "="*60)
        print(f"BACKTEST RESULTS - {self.strategy.name}")
        print("="*60)
        print(f"\nCapital Initial: ${self.results['initial_capital']:,.2f}")
        print(f"Capital Final: ${self.results['final_capital']:,.2f}")
        print(f"Retour Total: ${self.results['total_return']:,.2f} ({self.results['total_return_pct']:.2f}%)")
        print(f"\nNombre de Trades: {self.results['total_trades']}")
        print(f"Trades Gagnants: {self.results['winning_trades']} ({self.results['win_rate']:.2f}%)")
        print(f"Trades Perdants: {self.results['losing_trades']}")
        print(f"\nGain Moyen: ${self.results['avg_win']:,.2f}")
        print(f"Perte Moyenne: ${self.results['avg_loss']:,.2f}")
        print(f"Profit Factor: {self.results['profit_factor']:.2f}")
        print(f"\nDrawdown Maximum: {self.results['max_drawdown']:.2f}%")
        print(f"Sharpe Ratio: {self.results['sharpe_ratio']:.2f}")
        print("="*60 + "\n")
