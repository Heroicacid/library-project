word = "qwedcsdv"
sub = "qdv"

index = 0
for l in word:
    if word[index] == l and index < len(word):
        index += 1
        print("is_subsequence")
    else:
        print("No")