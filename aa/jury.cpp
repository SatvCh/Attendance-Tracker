#include <iostream>
#include <string>
using namespace std;

struct Node {
    string wasteType;
    double weight;
    Node* left;
    Node* right;

    Node(string type, double w) : wasteType(type), weight(w), left(nullptr), right(nullptr) {}
};

class WasteTree {
private:
    Node* root;

    Node* insert(Node* node, string type, double weight) {
        if (node == nullptr) {
            return new Node(type, weight);
        }
        if (weight < node->weight) {
            node->left = insert(node->left, type, weight);
        }
        else {
            node->right = insert(node->right, type, weight);
        }
        return node;
    }

    void inorder(Node* node) {
        if (node == nullptr) return;
        inorder(node->left);
        cout << "Type: " << node->wasteType << ", Weight: " << node->weight << "kg" << endl;
        inorder(node->right);
    }

    Node* remove(Node* node, string type, double weight) {
        if (node == nullptr) return node;

        if (weight < node->weight) {
            node->left = remove(node->left, type, weight);
        }
        else if (weight > node->weight) {
            node->right = remove(node->right, type, weight);
        }
        else {
            // If the weight is zero, we completely remove the node
            if (node->wasteType == type && node->weight == weight) {
                if (node->left == nullptr && node->right == nullptr) {
                    delete node;
                    return nullptr;
                }
                else if (node->left == nullptr) {
                    Node* temp = node->right;
                    delete node;
                    return temp;
                }
                else if (node->right == nullptr) {
                    Node* temp = node->left;
                    delete node;
                    return temp;
                }
                else {
                    Node* temp = minValueNode(node->right);
                    node->weight = temp->weight;
                    node->wasteType = temp->wasteType;
                    node->right = remove(node->right, temp->wasteType, temp->weight);
                }
            }
        }
        return node;
    }

    Node* minValueNode(Node* node) {
        Node* current = node;
        while (current && current->left != nullptr)
            current = current->left;
        return current;
    }

    Node* findWaste(Node* node, string type) {
        if (node == nullptr) return nullptr;

        if (node->wasteType == type) {
            return node;
        }

        if (type < node->wasteType) {
            return findWaste(node->left, type);
        }
        else {
            return findWaste(node->right, type);
        }
    }

public:
    WasteTree() : root(nullptr) {}

    void addWaste(string type, double weight) {
        root = insert(root, type, weight);
    }

    void displayWaste() {
        cout << "Waste Data (Inorder Traversal):\n";
        inorder(root);
    }

    void disposeWaste() {
        string type;
        double weight;
        cout << "Enter Waste Type to Dispose (Household/Commercial): ";
        cin >> type;
        cout << "Enter Weight of Waste to Dispose (kg): ";
        cin >> weight;

        // Find the waste node and reduce its weight
        Node* wasteNode = findWaste(root, type);
        if (wasteNode != nullptr) {
            if (wasteNode->weight >= weight) {
                wasteNode->weight -= weight;
                cout << "Waste with type " << type << " and " << weight << "kg has been disposed of. Remaining weight: "
                    << wasteNode->weight << "kg.\n";
                if (wasteNode->weight == 0) {
                    root = remove(root, type, weight); // Completely remove if weight is zero
                    cout << "All waste of type " << type << " has been disposed of.\n";
                }
            }
            else {
                cout << "Cannot dispose more waste than the current weight of " << wasteNode->weight << "kg.\n";
            }
        }
        else {
            cout << "No matching waste found to dispose.\n";
        }
    }
};

int main() {
    WasteTree tree;
    int choice;
    do {
        cout << "\n1. Add Waste Data\n2. Display Waste Data\n3. Dispose Waste\n4. Exit\nEnter your choice: ";
        cin >> choice;

        if (choice == 1) {
            string type;
            double weight;
            cout << "Enter Waste Type (Household/Commercial): ";
            cin >> type;
            cout << "Enter Weight (kg): ";
            cin >> weight;
            tree.addWaste(type, weight);
        }
        else if (choice == 2) {
            tree.displayWaste();
        }
        else if (choice == 3) {
            tree.disposeWaste();
        }
    } while (choice != 4);

    return 0;
}
