"""
Visualization module for chaff dispersion simulation results.

Provides 2D and 3D plotting capabilities for particle clouds and RCS data.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from typing import List, Dict, Optional


class Visualizer:
    """
    Handles visualization of simulation results.
    """

    def __init__(self, history: List[Dict]):
        """
        Initialize visualizer with simulation history.

        Args:
            history: List of simulation state dictionaries
        """
        self.history = history

    def plot_cloud_3d(self, time_index: int = -1, ax: Optional[plt.Axes] = None,
                     show_com: bool = True) -> plt.Axes:
        """
        Plot 3D scatter of chaff cloud at a specific time.

        Args:
            time_index: Index in history to plot (default: -1 for final state)
            ax: Optional matplotlib axis to plot on
            show_com: Whether to show center of mass marker

        Returns:
            Matplotlib axis object
        """
        if ax is None:
            fig = plt.figure(figsize=(10, 8))
            ax = fig.add_subplot(111, projection='3d')

        state = self.history[time_index]
        positions = state["positions"]

        # Plot particles
        ax.scatter(
            positions[:, 0],
            positions[:, 1],
            positions[:, 2],
            c='blue',
            marker='.',
            s=1,
            alpha=0.6,
            label='Chaff particles'
        )

        # Plot center of mass
        if show_com and "center_of_mass" in state:
            com = state["center_of_mass"]
            ax.scatter(
                com[0], com[1], com[2],
                c='red',
                marker='o',
                s=100,
                label='Center of mass'
            )

        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_zlabel('Z (m)')
        ax.set_title(f'Chaff Cloud at t={state["time"]:.2f}s')
        ax.legend()

        return ax

    def plot_spread_vs_time(self, ax: Optional[plt.Axes] = None) -> plt.Axes:
        """
        Plot cloud spread (RMS) versus time.

        Args:
            ax: Optional matplotlib axis

        Returns:
            Matplotlib axis object
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))

        times = [state["time"] for state in self.history]
        spreads = [state["spread"] for state in self.history]

        ax.plot(times, spreads, linewidth=2)
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Cloud Spread (m)')
        ax.set_title('Chaff Cloud Dispersion Over Time')
        ax.grid(True, alpha=0.3)

        return ax

    def plot_rcs_vs_time(self, ax: Optional[plt.Axes] = None) -> plt.Axes:
        """
        Plot RCS versus time.

        Args:
            ax: Optional matplotlib axis

        Returns:
            Matplotlib axis object
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))

        # Check if RCS data is available
        if "rcs_dbsm" not in self.history[0]:
            ax.text(0.5, 0.5, 'No RCS data available',
                   ha='center', va='center', transform=ax.transAxes)
            return ax

        times = [state["time"] for state in self.history]
        rcs_values = [state["rcs_dbsm"] for state in self.history]

        ax.plot(times, rcs_values, linewidth=2)
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('RCS (dBsm)')
        ax.set_title('Chaff Cloud Radar Cross Section Over Time')
        ax.grid(True, alpha=0.3)

        return ax

    def plot_trajectory_2d(self, plane: str = 'xy', ax: Optional[plt.Axes] = None) -> plt.Axes:
        """
        Plot 2D trajectory of center of mass.

        Args:
            plane: Which plane to plot ('xy', 'xz', or 'yz')
            ax: Optional matplotlib axis

        Returns:
            Matplotlib axis object
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 8))

        # Extract center of mass trajectory
        coms = np.array([state["center_of_mass"] for state in self.history])

        # Select coordinates based on plane
        if plane == 'xy':
            x, y = coms[:, 0], coms[:, 1]
            xlabel, ylabel = 'X (m)', 'Y (m)'
        elif plane == 'xz':
            x, y = coms[:, 0], coms[:, 2]
            xlabel, ylabel = 'X (m)', 'Z (m)'
        elif plane == 'yz':
            x, y = coms[:, 1], coms[:, 2]
            xlabel, ylabel = 'Y (m)', 'Z (m)'
        else:
            raise ValueError(f"Invalid plane: {plane}")

        # Plot trajectory
        ax.plot(x, y, 'b-', linewidth=2, label='Trajectory')
        ax.plot(x[0], y[0], 'go', markersize=10, label='Start')
        ax.plot(x[-1], y[-1], 'ro', markersize=10, label='End')

        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(f'Center of Mass Trajectory ({plane.upper()} plane)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.axis('equal')

        return ax

    def create_animation_3d(self, interval: int = 100,
                           filename: Optional[str] = None) -> FuncAnimation:
        """
        Create animated 3D visualization of cloud evolution.

        Args:
            interval: Delay between frames in milliseconds
            filename: If provided, save animation to this file

        Returns:
            FuncAnimation object
        """
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')

        # Determine axis limits from all data
        all_positions = np.vstack([state["positions"] for state in self.history])
        x_range = [all_positions[:, 0].min(), all_positions[:, 0].max()]
        y_range = [all_positions[:, 1].min(), all_positions[:, 1].max()]
        z_range = [all_positions[:, 2].min(), all_positions[:, 2].max()]

        # Add padding
        padding = 0.1
        x_range = [x_range[0] - padding * (x_range[1] - x_range[0]),
                   x_range[1] + padding * (x_range[1] - x_range[0])]
        y_range = [y_range[0] - padding * (y_range[1] - y_range[0]),
                   y_range[1] + padding * (y_range[1] - y_range[0])]
        z_range = [z_range[0] - padding * (z_range[1] - z_range[0]),
                   z_range[1] + padding * (z_range[1] - z_range[0])]

        scatter = None
        com_scatter = None
        time_text = None

        def init():
            nonlocal scatter, com_scatter, time_text
            ax.set_xlim(x_range)
            ax.set_ylim(y_range)
            ax.set_zlim(z_range)
            ax.set_xlabel('X (m)')
            ax.set_ylabel('Y (m)')
            ax.set_zlabel('Z (m)')
            return []

        def update(frame):
            nonlocal scatter, com_scatter, time_text

            ax.clear()
            ax.set_xlim(x_range)
            ax.set_ylim(y_range)
            ax.set_zlim(z_range)
            ax.set_xlabel('X (m)')
            ax.set_ylabel('Y (m)')
            ax.set_zlabel('Z (m)')

            state = self.history[frame]
            positions = state["positions"]
            com = state["center_of_mass"]

            scatter = ax.scatter(
                positions[:, 0],
                positions[:, 1],
                positions[:, 2],
                c='blue',
                marker='.',
                s=1,
                alpha=0.6
            )

            com_scatter = ax.scatter(
                com[0], com[1], com[2],
                c='red',
                marker='o',
                s=100
            )

            ax.set_title(f'Chaff Cloud Evolution - t={state["time"]:.2f}s')

            return [scatter, com_scatter]

        anim = FuncAnimation(
            fig,
            update,
            init_func=init,
            frames=len(self.history),
            interval=interval,
            blit=False
        )

        if filename:
            anim.save(filename, writer='pillow')

        return anim

    def plot_summary_dashboard(self, figsize: tuple = (16, 12)) -> plt.Figure:
        """
        Create a comprehensive dashboard with multiple plots.

        Args:
            figsize: Figure size tuple

        Returns:
            Matplotlib figure object
        """
        fig = plt.figure(figsize=figsize)

        # 3D cloud visualization
        ax1 = fig.add_subplot(2, 3, 1, projection='3d')
        self.plot_cloud_3d(time_index=0, ax=ax1)
        ax1.set_title('Initial Cloud')

        ax2 = fig.add_subplot(2, 3, 2, projection='3d')
        self.plot_cloud_3d(time_index=-1, ax=ax2)
        ax2.set_title('Final Cloud')

        # Spread vs time
        ax3 = fig.add_subplot(2, 3, 3)
        self.plot_spread_vs_time(ax=ax3)

        # Trajectory plots
        ax4 = fig.add_subplot(2, 3, 4)
        self.plot_trajectory_2d('xy', ax=ax4)

        ax5 = fig.add_subplot(2, 3, 5)
        self.plot_trajectory_2d('xz', ax=ax5)

        # RCS vs time (if available)
        ax6 = fig.add_subplot(2, 3, 6)
        self.plot_rcs_vs_time(ax=ax6)

        plt.tight_layout()

        return fig
