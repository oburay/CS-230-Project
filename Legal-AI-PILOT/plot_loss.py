import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

# Training loss values
epochs = [1, 2, 3]
train_loss = [0.14145147928169796, 0.10580157403435025, 0.09797424908195224]

# Create the plot
plt.figure(figsize=(10, 6))
plt.plot(epochs, train_loss, marker='o', linewidth=2, markersize=8, color='#2E86AB')
plt.xlabel('Epoch', fontsize=12)
plt.ylabel('Training Loss', fontsize=12)
plt.title('Legal-AI-PILOT Training Loss on Court Listener Dataset', fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.xticks(epochs)

# Add value labels on points
for i, (epoch, loss) in enumerate(zip(epochs, train_loss)):
    plt.annotate(f'{loss:.4f}',
                 xy=(epoch, loss),
                 xytext=(0, 10),
                 textcoords='offset points',
                 ha='center',
                 fontsize=10)

plt.tight_layout()
plt.savefig('training_loss.png', dpi=300, bbox_inches='tight')
print("✓ Plot saved to training_loss.png")
print(f"\nTraining Loss Summary:")
print(f"  Epoch 1: {train_loss[0]:.6f}")
print(f"  Epoch 2: {train_loss[1]:.6f}")
print(f"  Epoch 3: {train_loss[2]:.6f}")
print(f"  Total Reduction: {train_loss[0] - train_loss[2]:.6f} ({(1 - train_loss[2]/train_loss[0])*100:.1f}%)")
