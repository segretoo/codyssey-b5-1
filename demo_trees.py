"""보너스 3·4 확인용: python3 demo_trees.py"""
from mini_redis.binary_tree import BinaryTree
from mini_redis.bst import BinarySearchTree


def show(label, values):
    print(f"{label:<12}" + " ".join(str(value) for value in values))


def main():
    tree = BinaryTree()
    for value in (1, 2, 3, 4, 5, 6, 7):
        tree.insert(value)
    print("[이진 트리] 1~7을 레벨 순서로 삽입")
    show("preorder", tree.preorder())
    show("inorder", tree.inorder())
    show("postorder", tree.postorder())
    show("level", tree.level_order())

    bst = BinarySearchTree()
    for value in (50, 30, 70, 20, 40, 60, 80):
        bst.insert(value)
    print("\n[BST] 50 30 70 20 40 60 80 삽입")
    show("inorder", bst.inorder())
    print(f"search(60)  {bst.search(60)}")
    for value in (20, 30, 50):  # 자식 0개, 1개, 2개
        bst.delete(value)
        show(f"delete({value})", bst.inorder())


if __name__ == "__main__":
    main()
