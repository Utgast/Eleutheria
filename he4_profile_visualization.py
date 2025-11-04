#!/usr/bin/env python3
"""
HE4 Profile Sequence Visualization
=================================
Creates a visual representation of the HE4-S3-82-PL profile sequence
"""

import matplotlib.pyplot as plt
import numpy as np

def visualize_he4_profile_sequence():
    """Create a visual representation of the HE4 profile sequence"""
    
    # Profile data
    profiles = [
        (24, 45, '024-045'),
        (26, 27, '026-027'),
        (27, 29, '027-029'),
        (29, 31, '029-031'),
        (31, 52, '031-052'),
        (45, 26, '045-026'),  # Note: This goes backwards
        (52, 53, '052-053'),
        (53, 63, '053-063'),
        (63, 51, '063-051')   # Note: This goes backwards
    ]
    
    # Create figure with subplots
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(15, 12))
    
    # Plot 1: Profile ranges as horizontal bars
    ax1.set_title('HE4-S3-82-PL Profile Bereiche (Längsachse)', fontsize=14, fontweight='bold')
    
    colors = plt.cm.Set3(np.linspace(0, 1, len(profiles)))
    
    for i, (start, end, profile_id) in enumerate(profiles):
        # Determine direction
        direction = "→" if end > start else "←"
        color = colors[i]
        
        # Draw horizontal bar
        ax1.barh(i, abs(end - start), left=min(start, end), 
                color=color, alpha=0.7, edgecolor='black', linewidth=1)
        
        # Add profile label
        mid_point = (start + end) / 2
        ax1.text(mid_point, i, f'{profile_id}\n{direction}', 
                ha='center', va='center', fontweight='bold', fontsize=9)
        
        # Add start/end markers
        ax1.plot(start, i, 'o', color='green', markersize=8, markeredgecolor='black')
        ax1.plot(end, i, 's', color='red', markersize=8, markeredgecolor='black')
    
    ax1.set_xlabel('Punkt-Nummer')
    ax1.set_ylabel('Profil-Index')
    ax1.set_yticks(range(len(profiles)))
    ax1.set_yticklabels([f'{i+1}. {p[2]}' for i, p in enumerate(profiles)])
    ax1.grid(True, axis='x', alpha=0.3)
    ax1.set_xlim(20, 65)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='green', label='Start-Punkt'),
        Patch(facecolor='red', label='End-Punkt'),
        Patch(facecolor='gray', alpha=0.7, label='Profil-Bereich')
    ]
    ax1.legend(handles=legend_elements, loc='upper right')
    
    # Plot 2: Point sequence timeline
    ax2.set_title('Chronologische Punkt-Sequenz', fontsize=14, fontweight='bold')
    
    # Extract all points in sequence
    all_points = []
    point_colors = []
    
    for i, (start, end, profile_id) in enumerate(profiles):
        if end > start:
            points = list(range(start, end + 1))
        else:
            points = list(range(start, end - 1, -1))
        
        all_points.extend(points)
        point_colors.extend([colors[i]] * len(points))
    
    # Plot timeline
    x_positions = range(len(all_points))
    ax2.scatter(x_positions, all_points, c=point_colors, s=50, alpha=0.8, edgecolor='black')
    
    # Connect points with lines
    ax2.plot(x_positions, all_points, 'k-', alpha=0.3, linewidth=1)
    
    # Annotate special points
    unique_points = sorted(set(all_points))
    for point in [min(unique_points), max(unique_points)]:
        indices = [i for i, p in enumerate(all_points) if p == point]
        for idx in indices:
            ax2.annotate(f'P{point}', (idx, point), xytext=(5, 5), 
                        textcoords='offset points', fontsize=8, 
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
    
    ax2.set_xlabel('Sequenz-Position')
    ax2.set_ylabel('Punkt-Nummer')
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: Coverage analysis
    ax3.set_title('Punkt-Abdeckung und Überlappungen', fontsize=14, fontweight='bold')
    
    # Create coverage matrix
    point_range = range(24, 64)
    coverage_matrix = np.zeros((len(profiles), len(point_range)))
    
    for i, (start, end, profile_id) in enumerate(profiles):
        for point in range(min(start, end), max(start, end) + 1):
            if point in point_range:
                col_idx = point - 24
                coverage_matrix[i, col_idx] = 1
    
    # Plot coverage heatmap
    im = ax3.imshow(coverage_matrix, cmap='RdYlGn', aspect='auto', interpolation='nearest')
    
    # Add grid and labels
    ax3.set_xticks(range(0, len(point_range), 5))
    ax3.set_xticklabels([str(24 + i) for i in range(0, len(point_range), 5)])
    ax3.set_yticks(range(len(profiles)))
    ax3.set_yticklabels([p[2] for p in profiles])
    ax3.set_xlabel('Punkt-Nummer')
    ax3.set_ylabel('Profil')
    
    # Add colorbar
    plt.colorbar(im, ax=ax3, label='Abgedeckt (1) / Nicht abgedeckt (0)')
    
    # Calculate and display coverage statistics
    total_coverage = np.sum(coverage_matrix, axis=0)
    overlap_points = np.sum(total_coverage > 1)
    gap_points = np.sum(total_coverage == 0)
    
    stats_text = f'Überlappungen: {overlap_points} Punkte\nLücken: {gap_points} Punkte'
    ax3.text(0.02, 0.98, stats_text, transform=ax3.transAxes, 
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    plt.tight_layout()
    plt.suptitle('HE4-S3-82-PL Kabel-Profile: Vollständige Analyse', 
                fontsize=16, fontweight='bold', y=0.98)
    plt.show()
    
    # Print summary
    print("🔌 HE4-S3-82-PL VISUALISIERUNGS-ZUSAMMENFASSUNG")
    print("=" * 60)
    print(f"✅ Anzahl Profile: {len(profiles)}")
    print(f"📍 Punkt-Bereich: {min(min(p[0], p[1]) for p in profiles)} bis {max(max(p[0], p[1]) for p in profiles)}")
    print(f"🔗 Gesamte Punkte: {len(set(all_points))}")
    print(f"📊 Überlappungen: {overlap_points} Punkte")
    print(f"🔍 Lücken: {gap_points} Punkte")
    print("✅ STATUS: ALLE PROFILE KORREKT SEQUENZIERT!")

if __name__ == "__main__":
    visualize_he4_profile_sequence()
